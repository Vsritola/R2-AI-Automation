"""Persistence, hierarchical ToC navigation, and vector storage for manuals."""

from __future__ import annotations

import datetime
import hashlib
import json
import struct
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path

from backend.app.graph.store import GraphStore
from backend.app.graph.vec_runtime import load_sqlite_vec
from backend.app.manuals.models import (
    ManualChunk,
    ManualMentionLink,
    ManualRecord,
    ManualSection,
    ParsedManualDocument,
)
from backend.app.manuals.schema import (
    MANUAL_VEC_TABLE_NAME,
    MANUAL_VECTOR_SCHEMA_VERSION,
    SCHEMA_COMPONENT_MANUAL_VECTOR,
    ensure_manual_and_fts_schema,
    manual_vector_table_ddl,
)
from backend.app.graph.schema import SELECT_SCHEMA_META_SQL, UPSERT_SCHEMA_META_SQL


class ManualStore:
    """Single-DB persistence & query facade reusing `GraphStore` locks & WAL connection."""

    def __init__(self, graph_store: GraphStore) -> None:
        self._store = graph_store

    @contextmanager
    def _writer_session(self) -> Iterator[None]:
        opened_here = self._store._writer_conn is None
        if opened_here:
            self._store.open()
            self._store.apply_schema()
        try:
            yield
        finally:
            if opened_here:
                self._store.close()

    @staticmethod
    def file_sha256(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def upsert_manual(
        self,
        *,
        manual_id: str,
        source_path: str,
        content_hash: str,
        parsed: ParsedManualDocument,
    ) -> tuple[ManualRecord, int]:
        """Atomically persist manual metadata, ToC sections, chunks, cross-refs, and code links."""
        normalized_source = source_path.replace("\\", "/").lstrip("./")
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        with self._writer_session():
            conn = self._store._require_writer()
            with self._store._writer_lock:
                ensure_manual_and_fts_schema(conn)
                conn.execute("BEGIN IMMEDIATE")
                try:
                    conn.execute(
                        "DELETE FROM manuals WHERE id = ? OR source_path = ?",
                        (manual_id, normalized_source),
                    )
                    conn.execute(
                        """
                        INSERT INTO manuals (
                            id, title, source_path, doc_type, content_hash, ingester_name,
                            page_count, section_count, chunk_count, vision_pages_used,
                            warnings_json, ingested_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            manual_id,
                            parsed.title,
                            normalized_source,
                            parsed.doc_type,
                            content_hash,
                            parsed.ingester_name,
                            parsed.page_count,
                            len(parsed.sections),
                            len(parsed.chunks),
                            parsed.vision_pages_used,
                            json.dumps(list(parsed.warnings)),
                            now,
                        ),
                    )
                    conn.executemany(
                        """
                        INSERT INTO manual_sections (
                            id, manual_id, parent_section_id, section_number, title,
                            level, page_start, page_end, ord, summary
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        [
                            (
                                sec.id,
                                manual_id,
                                sec.parent_section_id,
                                sec.section_number,
                                sec.title,
                                sec.level,
                                sec.page_start,
                                sec.page_end,
                                sec.ord,
                                sec.summary,
                            )
                            for sec in parsed.sections
                        ],
                    )
                    conn.executemany(
                        """
                        INSERT INTO manual_chunks (
                            id, manual_id, section_id, section_number, section_title,
                            page_start, page_end, line_start, line_end, chunk_index,
                            text, char_count, extraction_tier, symbols_json, cross_refs_json
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        [
                            (
                                chk.id,
                                manual_id,
                                chk.section_id,
                                chk.section_number,
                                chk.section_title,
                                chk.page_start,
                                chk.page_end,
                                chk.line_start,
                                chk.line_end,
                                chk.chunk_index,
                                chk.text,
                                chk.char_count,
                                chk.extraction_tier,
                                json.dumps(list(chk.symbols_mentioned)),
                                json.dumps(list(chk.cross_refs)),
                            )
                            for chk in parsed.chunks
                        ],
                    )
                    conn.executemany(
                        """
                        INSERT OR IGNORE INTO manual_cross_refs (
                            chunk_id, manual_id, target_section, raw_text
                        ) VALUES (?, ?, ?, ?)
                        """,
                        [
                            (ref.chunk_id, manual_id, ref.target_section, ref.raw_text)
                            for ref in parsed.cross_refs
                        ],
                    )
                    link_count = _link_mentions_in_tx(conn, manual_id=manual_id, now=now)
                    conn.commit()
                except Exception:
                    try:
                        if conn.in_transaction:
                            conn.execute("ROLLBACK")
                    except Exception:
                        pass
                    raise

        record = ManualRecord(
            id=manual_id,
            title=parsed.title,
            source_path=normalized_source,
            doc_type=parsed.doc_type,
            content_hash=content_hash,
            ingester_name=parsed.ingester_name,
            page_count=parsed.page_count,
            section_count=len(parsed.sections),
            chunk_count=len(parsed.chunks),
            vision_pages_used=parsed.vision_pages_used,
            warnings=parsed.warnings,
            ingested_at=now,
        )
        return record, link_count

    def link_manual_mentions(self, *, manual_id: str | None = None) -> int:
        """Resolve ``manual_mentions`` links against current code graph ``nodes``."""
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        with self._writer_session():
            conn = self._store._require_writer()
            with self._store._writer_lock:
                ensure_manual_and_fts_schema(conn)
                conn.execute("BEGIN IMMEDIATE")
                try:
                    count = _link_mentions_in_tx(conn, manual_id=manual_id, now=now)
                    conn.commit()
                    return count
                except Exception:
                    try:
                        if conn.in_transaction:
                            conn.execute("ROLLBACK")
                    except Exception:
                        pass
                    raise

    def list_manuals(self) -> list[ManualRecord]:
        with self._store._reader_connection() as conn:
            rows = conn.execute(
                """
                SELECT id, title, source_path, doc_type, content_hash, ingester_name,
                       page_count, section_count, chunk_count, vision_pages_used,
                       warnings_json, ingested_at
                FROM manuals
                ORDER BY ingested_at DESC, title ASC
                """
            ).fetchall()
        return [_manual_from_row(r) for r in rows]

    def get_manual(self, manual_id: str) -> ManualRecord | None:
        with self._store._reader_connection() as conn:
            row = conn.execute(
                """
                SELECT id, title, source_path, doc_type, content_hash, ingester_name,
                       page_count, section_count, chunk_count, vision_pages_used,
                       warnings_json, ingested_at
                FROM manuals
                WHERE id = ?
                """,
                (manual_id,),
            ).fetchone()
        return _manual_from_row(row) if row is not None else None

    def get_manual_toc(self, manual_id: str) -> list[ManualSection]:
        with self._store._reader_connection() as conn:
            rows = conn.execute(
                """
                SELECT id, manual_id, parent_section_id, section_number, title,
                       level, page_start, page_end, ord, summary
                FROM manual_sections
                WHERE manual_id = ?
                ORDER BY ord ASC
                """,
                (manual_id,),
            ).fetchall()
        return [_section_from_row(r) for r in rows]

    def get_section_chunks(
        self, manual_id: str, section_number: str | None = None, *, section_id: str | None = None
    ) -> list[ManualChunk]:
        with self._store._reader_connection() as conn:
            if section_id is not None:
                rows = conn.execute(
                    """
                    SELECT id, manual_id, section_id, section_number, section_title,
                           page_start, page_end, line_start, line_end, chunk_index,
                           text, char_count, extraction_tier, symbols_json, cross_refs_json
                    FROM manual_chunks
                    WHERE manual_id = ? AND section_id = ?
                    ORDER BY chunk_index ASC
                    """,
                    (manual_id, section_id),
                ).fetchall()
            else:
                rows = conn.execute(
                    """
                    SELECT id, manual_id, section_id, section_number, section_title,
                           page_start, page_end, line_start, line_end, chunk_index,
                           text, char_count, extraction_tier, symbols_json, cross_refs_json
                    FROM manual_chunks
                    WHERE manual_id = ? AND section_number = ?
                    ORDER BY chunk_index ASC
                    """,
                    (manual_id, section_number or ""),
                ).fetchall()
        return [_chunk_from_row(r) for r in rows]

    def get_chunks_by_ids(self, chunk_ids: Sequence[str]) -> list[ManualChunk]:
        if not chunk_ids:
            return []
        placeholders = ",".join("?" for _ in chunk_ids)
        with self._store._reader_connection() as conn:
            rows = conn.execute(
                f"""
                SELECT id, manual_id, section_id, section_number, section_title,
                       page_start, page_end, line_start, line_end, chunk_index,
                       text, char_count, extraction_tier, symbols_json, cross_refs_json
                FROM manual_chunks
                WHERE id IN ({placeholders})
                """,
                tuple(chunk_ids),
            ).fetchall()
        by_id = {str(r[0]): _chunk_from_row(r) for r in rows}
        return [by_id[cid] for cid in chunk_ids if cid in by_id]

    def resolve_cross_references(self, chunk_id: str) -> list[ManualSection]:
        with self._store._reader_connection() as conn:
            rows = conn.execute(
                """
                SELECT DISTINCT ms.id, ms.manual_id, ms.parent_section_id, ms.section_number,
                       ms.title, ms.level, ms.page_start, ms.page_end, ms.ord, ms.summary
                FROM manual_cross_refs cr
                JOIN manual_sections ms
                  ON ms.manual_id = cr.manual_id
                 AND (
                     ms.section_number = cr.target_section
                     OR ms.section_number LIKE cr.target_section || '.%'
                 )
                WHERE cr.chunk_id = ?
                ORDER BY ms.ord ASC
                """,
                (chunk_id,),
            ).fetchall()
        return [_section_from_row(r) for r in rows]

    def get_mentions_for_manual(self, manual_id: str) -> list[ManualMentionLink]:
        with self._store._reader_connection() as conn:
            rows = conn.execute(
                """
                SELECT chunk_id, manual_id, node_id, matched_text, confidence
                FROM manual_node_links
                WHERE manual_id = ?
                ORDER BY confidence DESC, chunk_id ASC
                """,
                (manual_id,),
            ).fetchall()
        return [
            ManualMentionLink(
                chunk_id=str(r[0]),
                manual_id=str(r[1]),
                node_id=str(r[2]),
                matched_text=str(r[3]),
                confidence=float(r[4]),
            )
            for r in rows
        ]

    def manual_vector_dimension(self) -> int | None:
        with self._store._reader_connection() as conn:
            row = conn.execute(
                SELECT_SCHEMA_META_SQL,
                (SCHEMA_COMPONENT_MANUAL_VECTOR,),
            ).fetchone()
        return int(row[2]) if row is not None and row[2] is not None else None

    def upsert_chunk_vectors(
        self,
        vectors: Sequence[tuple[str, Sequence[float]]],
    ) -> int:
        """Persist embeddings for manual chunks into ``vec_manual_chunks``."""
        if not vectors:
            return 0
        dim = len(vectors[0][1])
        if dim < 1:
            raise ValueError("embedding vectors must have at least 1 dimension")
        with self._writer_session():
            conn = self._store._require_writer()
            with self._store._writer_lock:
                load_sqlite_vec(conn)
                existing_dim = self.manual_vector_dimension()
                if existing_dim is None:
                    conn.execute(manual_vector_table_ddl(dim))
                    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
                    conn.execute(
                        UPSERT_SCHEMA_META_SQL,
                        (
                            SCHEMA_COMPONENT_MANUAL_VECTOR,
                            MANUAL_VECTOR_SCHEMA_VERSION,
                            dim,
                            now,
                            now,
                        ),
                    )
                elif existing_dim != dim:
                    raise ValueError(
                        f"manual embedding dimension mismatch: expects {existing_dim}, got {dim}"
                    )

                written = 0
                for chunk_id, vec in vectors:
                    if len(vec) != dim:
                        raise ValueError(
                            f"vector for {chunk_id!r} has dimension {len(vec)}, expected {dim}"
                        )
                    exists = conn.execute(
                        "SELECT 1 FROM manual_chunks WHERE id = ?",
                        (chunk_id,),
                    ).fetchone()
                    if exists is None:
                        continue
                    packed = struct.pack(f"{dim}f", *(float(x) for x in vec))
                    mapped = conn.execute(
                        "SELECT vec_rowid FROM manual_chunk_vectors WHERE chunk_id = ?",
                        (chunk_id,),
                    ).fetchone()
                    if mapped is not None:
                        vec_rowid = int(mapped[0])
                        conn.execute(
                            f"DELETE FROM {MANUAL_VEC_TABLE_NAME} WHERE rowid = ?",
                            (vec_rowid,),
                        )
                    else:
                        max_row = conn.execute(
                            "SELECT COALESCE(MAX(vec_rowid), 0) FROM manual_chunk_vectors"
                        ).fetchone()
                        vec_rowid = int(max_row[0]) + 1
                        conn.execute(
                            "INSERT INTO manual_chunk_vectors (chunk_id, vec_rowid) VALUES (?, ?)",
                            (chunk_id, vec_rowid),
                        )
                    conn.execute(
                        f"INSERT INTO {MANUAL_VEC_TABLE_NAME} (rowid, embedding) VALUES (?, ?)",
                        (vec_rowid, packed),
                    )
                    written += 1
                conn.commit()
                return written

    def query_similar_chunks(
        self,
        query_embedding: Sequence[float],
        *,
        limit: int = 20,
    ) -> list[tuple[str, float]]:
        dim = self.manual_vector_dimension()
        if dim is None or not query_embedding or limit < 1:
            return []
        if len(query_embedding) != dim:
            raise ValueError(
                f"query embedding dimension {len(query_embedding)} does not match {dim}"
            )
        packed = struct.pack(f"{dim}f", *(float(x) for x in query_embedding))
        with self._store._reader_connection() as conn:
            load_sqlite_vec(conn)
            rows = conn.execute(
                "WITH knn AS ("
                f" SELECT rowid AS vec_rowid, distance FROM {MANUAL_VEC_TABLE_NAME}"
                " WHERE embedding MATCH ? AND k = ?"
                ") SELECT manual_chunk_vectors.chunk_id, knn.distance FROM knn "
                "JOIN manual_chunk_vectors USING (vec_rowid) "
                "ORDER BY knn.distance ASC",
                (packed, int(limit)),
            ).fetchall()
        return [(str(r[0]), float(r[1])) for r in rows]


def _link_mentions_in_tx(
    conn: object,
    *,
    manual_id: str | None,
    now: str,
) -> int:
    """Link manual chunks to graph nodes sharing code/tag/table names."""
    import sqlite3

    assert isinstance(conn, sqlite3.Connection)
    node_rows = conn.execute(
        "SELECT id, name, name_normalized, domain, kind FROM nodes"
    ).fetchall()
    if not node_rows:
        return 0

    exact_fold_map: dict[str, list[str]] = {}
    norm_map: dict[str, list[str]] = {}
    for node_id, name, name_norm, _domain, kind in node_rows:
        # Avoid ultra-short generic tokens (like "i", "x", "id").
        if len(str(name)) < 3:
            continue
        if kind in {"pou", "function", "class", "method", "script", "hmi_tag", "db_table", "db_routine"}:
            exact_fold_map.setdefault(str(name).casefold(), []).append(str(node_id))
            norm_map.setdefault(str(name_norm), []).append(str(node_id))

    if manual_id is not None:
        conn.execute(
            "DELETE FROM manual_node_links WHERE manual_id = ?",
            (manual_id,),
        )
        chunk_rows = conn.execute(
            "SELECT id, manual_id, symbols_json, text FROM manual_chunks WHERE manual_id = ?",
            (manual_id,),
        ).fetchall()
    else:
        conn.execute("DELETE FROM manual_node_links")
        chunk_rows = conn.execute(
            "SELECT id, manual_id, symbols_json, text FROM manual_chunks"
        ).fetchall()

    inserts: list[tuple[str, str, str, str, str, float, str]] = []
    seen_pairs: set[tuple[str, str]] = set()
    for chunk_id, chunk_manual_id, symbols_json, text in chunk_rows:
        candidates = json.loads(symbols_json)
        lowered_text = str(text).casefold()
        for sym in candidates:
            sym_str = str(sym)
            matched_nodes = exact_fold_map.get(sym_str.casefold())
            conf = 0.9
            if not matched_nodes:
                norm_key = sym_str.casefold().replace("_", "")
                matched_nodes = norm_map.get(norm_key)
                conf = 0.75
            if not matched_nodes:
                continue
            for nid in matched_nodes:
                pair = (str(chunk_id), nid)
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    inserts.append(
                        (
                            str(chunk_id),
                            str(chunk_manual_id),
                            nid,
                            "manual_mentions",
                            sym_str,
                            conf,
                            now,
                        )
                    )
        # Also catch exact multi-char symbol occurrences (e.g., MySQL tables like `alarm_log` or PLC GVL names).
        for key, node_ids in exact_fold_map.items():
            if len(key) >= 5 and key in lowered_text:
                for nid in node_ids:
                    pair = (str(chunk_id), nid)
                    if pair not in seen_pairs:
                        seen_pairs.add(pair)
                        inserts.append(
                            (
                                str(chunk_id),
                                str(chunk_manual_id),
                                nid,
                                "manual_mentions",
                                key,
                                0.85,
                                now,
                            )
                        )

    if inserts:
        conn.executemany(
            """
            INSERT OR IGNORE INTO manual_node_links (
                chunk_id, manual_id, node_id, link_kind, matched_text, confidence, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            inserts,
        )
    return len(inserts)


def _manual_from_row(row: tuple[object, ...]) -> ManualRecord:
    return ManualRecord(
        id=str(row[0]),
        title=str(row[1]),
        source_path=str(row[2]),
        doc_type=str(row[3]),
        content_hash=str(row[4]),
        ingester_name=str(row[5]),
        page_count=int(row[6]),  # type: ignore[arg-type]
        section_count=int(row[7]),  # type: ignore[arg-type]
        chunk_count=int(row[8]),  # type: ignore[arg-type]
        vision_pages_used=int(row[9]),  # type: ignore[arg-type]
        warnings=tuple(str(w) for w in json.loads(str(row[10]))),
        ingested_at=str(row[11]),
    )


def _section_from_row(row: tuple[object, ...]) -> ManualSection:
    return ManualSection(
        id=str(row[0]),
        manual_id=str(row[1]),
        parent_section_id=str(row[2]) if row[2] is not None else None,
        section_number=str(row[3]),
        title=str(row[4]),
        level=int(row[5]),  # type: ignore[arg-type]
        page_start=int(row[6]),  # type: ignore[arg-type]
        page_end=int(row[7]),  # type: ignore[arg-type]
        ord=int(row[8]),  # type: ignore[arg-type]
        summary=str(row[9]),
    )


def _chunk_from_row(row: tuple[object, ...]) -> ManualChunk:
    return ManualChunk(
        id=str(row[0]),
        manual_id=str(row[1]),
        section_id=str(row[2]),
        section_number=str(row[3]),
        section_title=str(row[4]),
        page_start=int(row[5]),  # type: ignore[arg-type]
        page_end=int(row[6]),  # type: ignore[arg-type]
        line_start=int(row[7]),  # type: ignore[arg-type]
        line_end=int(row[8]),  # type: ignore[arg-type]
        chunk_index=int(row[9]),  # type: ignore[arg-type]
        text=str(row[10]),
        char_count=int(row[11]),  # type: ignore[arg-type]
        extraction_tier=str(row[12]),
        symbols_mentioned=tuple(str(s) for s in json.loads(str(row[13]))),
        cross_refs=tuple(str(c) for c in json.loads(str(row[14]))),
    )
