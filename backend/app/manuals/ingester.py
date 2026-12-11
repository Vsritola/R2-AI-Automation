"""Pluggable PDF, Markdown, OCR, and Tier-3 Multimodal Vision manual ingesters."""

from __future__ import annotations

import hashlib
import importlib.util
import re
from abc import ABC, abstractmethod
from pathlib import Path

from backend.app.llm.provider import LLMProvider, VisionImage
from backend.app.manuals.models import (
    ManualChunk,
    ManualCrossRef,
    ManualSection,
    ParsedManualDocument,
)

_MD_HEADING_RE = re.compile(r"^(#{1,4})\s+(.+?)\s*$")
_NUMBERED_SECTION_RE = re.compile(
    r"^(?:\*\*)?(\d+(?:\.\d+){0,3})[\.\):]?\s+([A-Z][^\n]{2,90})(?:\*\*)?\s*$"
)
_BULLET_DOTTED_SECTION_RE = re.compile(
    r"^-\s+(?:\*\*)?(\d+\.\d+(?:\.\d+){0,2})[\.\):]?\s+([A-Z][^\n]{2,90})(?:\*\*)?\s*$"
)
_LEADING_NUM_RE = re.compile(r"^(\d+(?:\.\d+){0,3})\s+(.+)$")
_CROSS_REF_RE = re.compile(
    r"\b(?:[Ss]ee\s+)?(?:Section|Clause|Table|Appendix)\s+(\d+(?:\.\d+)*)\b"
)
_SYMBOL_MENTION_RE = re.compile(
    r"\b("
    r"[A-Z]{2,6}-\d{2,5}"
    r"|(?:FB|PRG|GVL|ST|DUT|NVL|IO)_[A-Za-z0-9_]+"
    r"|F_[A-Z][A-Za-z0-9_]+"
    r"|[A-Za-z][A-Za-z0-9]*_[A-Za-z0-9_]+"
    r"|0x[0-9A-Fa-f]{2,8}"
    r"|[A-Z][a-z]+[A-Z][A-Za-z0-9]*"
    r")\b"
)

_MIN_PAGE_TEXT_CHARS = 40
_DEFAULT_MAX_CHUNK_CHARS = 1600


def manual_id_for_source(source_path: str) -> str:
    """Stable deterministic identifier derived from canonical relative source path."""
    normalized = source_path.replace("\\", "/").lstrip("./")
    digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:24]
    return f"man:{digest}"


def _extract_symbols(text: str) -> tuple[str, ...]:
    seen: list[str] = []
    known: set[str] = set()
    for match in _SYMBOL_MENTION_RE.finditer(text):
        token = match.group(1)
        if len(token) < 3 or token in known:
            continue
        known.add(token)
        seen.append(token)
    return tuple(seen)


def _extract_cross_refs(text: str) -> list[tuple[str, str]]:
    refs: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for match in _CROSS_REF_RE.finditer(text):
        key = (match.group(1), match.group(0))
        if key not in seen:
            seen.add(key)
            refs.append(key)
    return refs


def _split_body_preserving_tables(
    lines: list[tuple[int, int, str]],
    *,
    max_chars: int,
) -> list[list[tuple[int, int, str]]]:
    """Group `(page, line_no, text)` rows into <=max_chars slices without tearing tables."""
    if not lines:
        return []
    groups: list[list[tuple[int, int, str]]] = []
    current: list[tuple[int, int, str]] = []
    cur_len = 0

    for page_no, line_no, text in lines:
        stripped = text.strip()
        is_table_row = stripped.startswith("|") or stripped.startswith("+--")
        line_len = len(text) + 1
        if current and cur_len + line_len > max_chars and not is_table_row:
            groups.append(current)
            current = [(page_no, line_no, text)]
            cur_len = line_len
        else:
            current.append((page_no, line_no, text))
            cur_len += line_len
    if current:
        groups.append(current)
    return groups


def build_hierarchy_from_pages(
    *,
    manual_id: str,
    title: str,
    doc_type: str,
    ingester_name: str,
    pages: list[tuple[int, str, str]],
    warnings: list[str],
    vision_pages_used: int = 0,
    max_chunk_chars: int = _DEFAULT_MAX_CHUNK_CHARS,
) -> ParsedManualDocument:
    """Convert `(page_number, tier, markdown_text)` pages into ToC sections and chunks."""
    numbered_lines: list[tuple[int, int, str, str]] = []
    running_line = 0
    for page_no, tier, page_text in pages:
        for raw_line in page_text.splitlines():
            running_line += 1
            numbered_lines.append((page_no, running_line, tier, raw_line))

    if not numbered_lines:
        numbered_lines.append((1, 1, "empty", f"# {title}\n"))

    sections_raw: list[dict[str, object]] = []
    parent_stack: list[tuple[int, str]] = []
    auto_counters = [0, 0, 0, 0]

    def _start_section(
        *,
        level: int,
        heading_text: str,
        explicit_num: str | None,
        page_no: int,
        line_no: int,
    ) -> dict[str, object]:
        clamped = max(1, min(level, 4))
        while parent_stack and parent_stack[-1][0] >= clamped:
            parent_stack.pop()
        if explicit_num:
            sec_num = explicit_num
        else:
            auto_counters[clamped - 1] += 1
            for idx in range(clamped, 4):
                auto_counters[idx] = 0
            sec_num = ".".join(
                str(max(1, auto_counters[i])) for i in range(clamped)
            )
        ord_idx = len(sections_raw)
        sec_id = f"{manual_id}:sec:{ord_idx}"
        parent_id = parent_stack[-1][1] if parent_stack else None
        parent_stack.append((clamped, sec_id))
        rec: dict[str, object] = {
            "id": sec_id,
            "parent_section_id": parent_id,
            "section_number": sec_num,
            "title": heading_text.strip(),
            "level": clamped,
            "page_start": page_no,
            "page_end": page_no,
            "ord": ord_idx,
            "lines": [],
            "tiers": set(),
            "start_line": line_no,
        }
        sections_raw.append(rec)
        return rec

    current_sec: dict[str, object] | None = None
    in_code_fence = False

    for page_no, line_no, tier, line in numbered_lines:
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code_fence = not in_code_fence

        matched_heading = False
        if not in_code_fence:
            m_md = _MD_HEADING_RE.match(stripped)
            if m_md:
                hashes, body = m_md.group(1), m_md.group(2).strip()
                m_num = _LEADING_NUM_RE.match(body)
                if m_num:
                    sec_num = m_num.group(1)
                    sec_title = m_num.group(2).strip()
                    level = max(len(hashes), len(sec_num.split(".")))
                    current_sec = _start_section(
                        level=level,
                        heading_text=sec_title,
                        explicit_num=sec_num,
                        page_no=page_no,
                        line_no=line_no,
                    )
                else:
                    current_sec = _start_section(
                        level=len(hashes),
                        heading_text=body,
                        explicit_num=None,
                        page_no=page_no,
                        line_no=line_no,
                    )
                matched_heading = True
            else:
                m_plain = _NUMBERED_SECTION_RE.match(stripped) or _BULLET_DOTTED_SECTION_RE.match(stripped)
                if m_plain and not stripped.endswith((".", ";", ",")):
                    sec_num = m_plain.group(1)
                    sec_title = m_plain.group(2).strip()
                    current_sec = _start_section(
                        level=len(sec_num.split(".")),
                        heading_text=sec_title,
                        explicit_num=sec_num,
                        page_no=page_no,
                        line_no=line_no,
                    )
                    matched_heading = True

        if current_sec is None:
            current_sec = _start_section(
                level=1,
                heading_text=title,
                explicit_num="1",
                page_no=page_no,
                line_no=line_no,
            )

        current_sec["page_end"] = max(int(current_sec["page_end"]), page_no)  # type: ignore[arg-type]
        tiers_set = current_sec["tiers"]
        assert isinstance(tiers_set, set)
        tiers_set.add(tier)
        if not matched_heading:
            line_bucket = current_sec["lines"]
            assert isinstance(line_bucket, list)
            line_bucket.append((page_no, line_no, line))

    sections_out: list[ManualSection] = []
    chunks_out: list[ManualChunk] = []
    cross_refs_out: list[ManualCrossRef] = []

    for rec in sections_raw:
        line_bucket = rec["lines"]
        assert isinstance(line_bucket, list)
        non_empty = [(p, ln, txt) for p, ln, txt in line_bucket if txt.strip()]
        if not non_empty:
            non_empty = [
                (
                    int(rec["page_start"]),  # type: ignore[arg-type]
                    int(rec["start_line"]),  # type: ignore[arg-type]
                    f"{rec['section_number']} {rec['title']}",
                )
            ]
        summary_text = " ".join(txt.strip() for _, _, txt in non_empty[:3])[:240]
        sec_model = ManualSection(
            id=str(rec["id"]),
            manual_id=manual_id,
            parent_section_id=(
                str(rec["parent_section_id"])
                if rec["parent_section_id"] is not None
                else None
            ),
            section_number=str(rec["section_number"]),
            title=str(rec["title"]),
            level=int(rec["level"]),  # type: ignore[arg-type]
            page_start=int(rec["page_start"]),  # type: ignore[arg-type]
            page_end=int(rec["page_end"]),  # type: ignore[arg-type]
            ord=int(rec["ord"]),  # type: ignore[arg-type]
            summary=summary_text,
        )
        sections_out.append(sec_model)

        tiers_set = rec["tiers"]
        assert isinstance(tiers_set, set)
        dominant_tier = (
            "vision_llm"
            if "vision_llm" in tiers_set
            else ("rapidocr" if "rapidocr" in tiers_set else next(iter(tiers_set), "markdown"))
        )
        groups = _split_body_preserving_tables(non_empty, max_chars=max_chunk_chars)
        for chunk_idx, group in enumerate(groups):
            body_text = "\n".join(txt for _, _, txt in group).strip()
            if not body_text:
                continue
            chunk_id = f"{sec_model.id}:chk:{chunk_idx}"
            extracted_refs = _extract_cross_refs(body_text)
            for target_sec, raw_ref in extracted_refs:
                cross_refs_out.append(
                    ManualCrossRef(
                        chunk_id=chunk_id,
                        manual_id=manual_id,
                        target_section=target_sec,
                        raw_text=raw_ref,
                    )
                )
            chunks_out.append(
                ManualChunk(
                    id=chunk_id,
                    manual_id=manual_id,
                    section_id=sec_model.id,
                    section_number=sec_model.section_number,
                    section_title=sec_model.title,
                    page_start=group[0][0],
                    page_end=group[-1][0],
                    line_start=group[0][1],
                    line_end=group[-1][1],
                    chunk_index=chunk_idx,
                    text=body_text,
                    char_count=len(body_text),
                    extraction_tier=dominant_tier,
                    symbols_mentioned=_extract_symbols(
                        f"{sec_model.title}\n{body_text}"
                    ),
                    cross_refs=tuple(ref_sec for ref_sec, _ in extracted_refs),
                )
            )

    return ParsedManualDocument(
        title=title,
        doc_type=doc_type,
        ingester_name=ingester_name,
        page_count=max(1, len(pages)),
        vision_pages_used=vision_pages_used,
        sections=tuple(sections_out),
        chunks=tuple(chunks_out),
        cross_refs=tuple(cross_refs_out),
        warnings=tuple(warnings),
    )


class ManualIngester(ABC):
    """Pluggable interface for turning PDF/Markdown/text manuals into ToC + chunks."""

    name: str

    @abstractmethod
    async def ingest(
        self,
        path: Path,
        *,
        manual_id: str,
        title: str | None = None,
        vision_provider: LLMProvider | None = None,
    ) -> ParsedManualDocument:
        """Parse ``path`` into a hierarchical ``ParsedManualDocument``."""


class FastOcrManualIngester(ManualIngester):
    """Tier-1 (`pymupdf4llm`) + Tier-2 (`rapidocr-onnxruntime`) + Tier-3 Vision ingester."""

    name = "fast_ocr_hybrid"

    def __init__(self, *, min_page_chars: int = _MIN_PAGE_TEXT_CHARS) -> None:
        self.min_page_chars = min_page_chars
        self._rapidocr_engine: object | None = None

    def _run_direct_rapidocr(self, png_bytes: bytes) -> str:
        from rapidocr_onnxruntime import RapidOCR  # type: ignore[import-not-found]

        if self._rapidocr_engine is None:
            self._rapidocr_engine = RapidOCR()
        result, _ = self._rapidocr_engine(png_bytes)  # type: ignore[misc]
        if not result:
            return ""
        lines = [str(item[1]).strip() for item in result if len(item) >= 2 and item[1]]
        return "\n".join(line for line in lines if line)

    async def ingest(
        self,
        path: Path,
        *,
        manual_id: str,
        title: str | None = None,
        vision_provider: LLMProvider | None = None,
    ) -> ParsedManualDocument:
        suffix = path.suffix.casefold()
        resolved_title = title or path.stem.replace("_", " ")
        if suffix in {".md", ".markdown", ".txt", ".rst"}:
            raw_text = path.read_text(encoding="utf-8", errors="replace")
            return build_hierarchy_from_pages(
                manual_id=manual_id,
                title=resolved_title,
                doc_type="markdown" if suffix in {".md", ".markdown"} else "text",
                ingester_name=self.name,
                pages=[(1, "markdown", raw_text)],
                warnings=[],
                vision_pages_used=0,
            )

        if suffix != ".pdf":
            raise ValueError(f"Unsupported manual format: {path.suffix!r}")

        import pymupdf  # type: ignore[import-not-found]
        import pymupdf4llm  # type: ignore[import-not-found]

        doc = pymupdf.open(str(path))
        warnings: list[str] = []
        vision_pages_used = 0
        pages_out: list[tuple[int, str, str]] = []
        try:
            page_chunks = pymupdf4llm.to_markdown(doc, page_chunks=True)
            for idx in range(len(doc)):
                page_no = idx + 1
                chunk_dict = page_chunks[idx] if idx < len(page_chunks) else {}
                text = str(chunk_dict.get("text", "")).strip()
                tier = "pymupdf4llm"

                if _is_low_yield_page(text, self.min_page_chars):
                    page = doc[idx]
                    png_bytes = page.get_pixmap(dpi=180).tobytes("png")
                    ocr_text = self._run_direct_rapidocr(png_bytes).strip()
                    if not _is_low_yield_page(ocr_text, self.min_page_chars):
                        text = ocr_text
                        tier = "rapidocr"
                    elif vision_provider is not None:
                        vision_prompt = (
                            f"Transcribe page {page_no} of engineering manual "
                            f"'{resolved_title}' into clean Markdown. Preserve all "
                            "section numbers, headings, alarm/fault codes, wiring pin "
                            "labels, register addresses, and multi-column tables."
                        )
                        try:
                            text = (
                                await vision_provider.complete_vision(
                                    vision_prompt,
                                    [VisionImage(data=png_bytes, mime_type="image/png")],
                                    system=(
                                        "You are a precision technical manual OCR engine. "
                                        "Return accurate Markdown with zero fabricated values."
                                    ),
                                )
                            ).strip()
                            tier = "vision_llm"
                            vision_pages_used += 1
                        except Exception as exc:
                            warnings.append(
                                f"page {page_no}: Tier-3 vision fallback failed ({exc})"
                            )
                            text = ocr_text or text or f"[Low-yield graphic page {page_no}]"
                            tier = "rapidocr"
                    else:
                        warnings.append(
                            f"page {page_no}: low extracted text yield ({len(text)} chars) "
                            "and no multimodal vision provider is configured"
                        )
                        text = ocr_text or text or f"[Low-yield graphic page {page_no}]"
                        tier = "rapidocr"

                pages_out.append((page_no, tier, text))
        finally:
            doc.close()

        return build_hierarchy_from_pages(
            manual_id=manual_id,
            title=resolved_title,
            doc_type="pdf",
            ingester_name=self.name,
            pages=pages_out,
            warnings=warnings,
            vision_pages_used=vision_pages_used,
        )


def _is_low_yield_page(text: str, min_chars: int) -> bool:
    stripped = text.strip()
    if len(stripped) < min_chars:
        return True
    replacement_count = stripped.count("\ufffd")
    return (replacement_count / max(1, len(stripped))) > 0.15


class DoclingManualIngester(ManualIngester):
    """Optional Tier-1 adapter wrapping ``docling`` when installed."""

    name = "docling"

    @staticmethod
    def is_available() -> bool:
        return importlib.util.find_spec("docling") is not None

    async def ingest(
        self,
        path: Path,
        *,
        manual_id: str,
        title: str | None = None,
        vision_provider: LLMProvider | None = None,
    ) -> ParsedManualDocument:
        if not self.is_available():
            raise RuntimeError(
                "Docling is not installed in this environment; install 'docling' "
                "or use FastOcrManualIngester."
            )
        from docling.document_converter import DocumentConverter  # type: ignore[import-not-found]

        converter = DocumentConverter()
        result = converter.convert(str(path))
        markdown = result.document.export_to_markdown()
        resolved_title = title or path.stem.replace("_", " ")
        return build_hierarchy_from_pages(
            manual_id=manual_id,
            title=resolved_title,
            doc_type="pdf",
            ingester_name=self.name,
            pages=[(1, "docling", markdown)],
            warnings=[],
            vision_pages_used=0,
        )


def get_manual_ingester(*, prefer_docling: bool = False) -> ManualIngester:
    """Return the configured pluggable manual ingester instance."""
    if prefer_docling and DoclingManualIngester.is_available():
        return DoclingManualIngester()
    return FastOcrManualIngester()
