"""Data contracts for Bounded Recursive Language Models (RLM)."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class RlmCitation(BaseModel):
    """Source-grounded page/line/section citation attached to an RLM answer."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    source_path: str
    item_type: Literal["manual_chunk", "code"]
    title: str
    section_number: str | None = None
    page_start: int | None = None
    page_end: int | None = None
    line_start: int = Field(ge=1)
    line_end: int = Field(ge=1)
    snippet: str = ""


class RlmTraceNode(BaseModel):
    """One node in the Recursive Execution Call Tree (Root -> Sub-Reader -> Cross-Ref)."""

    model_config = ConfigDict(extra="forbid", frozen=True, protected_namespaces=())

    node_id: str
    depth: int = Field(ge=0)
    role: Literal["root_controller", "tool_call", "sub_reader"]
    action: str
    model_used: str
    prompt_tokens_est: int = Field(ge=0)
    response_tokens_est: int = Field(ge=0)
    duration_ms: float = Field(ge=0.0)
    input_summary: str
    output_summary: str
    citations: tuple[RlmCitation, ...] = ()
    children: tuple[RlmTraceNode, ...] = ()


RlmTraceNode.model_rebuild()


class RlmExecutionStats(BaseModel):
    """Execution bounds and token-economy metrics for an RLM run."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    max_depth_configured: int = Field(ge=1)
    max_depth_reached: int = Field(ge=0)
    subcalls_used: int = Field(ge=0)
    max_subcalls_configured: int = Field(ge=1)
    root_model: str
    sub_model: str
    total_prompt_tokens: int = Field(ge=0)
    total_completion_tokens: int = Field(ge=0)
    peak_single_call_tokens: int = Field(ge=0)
    elapsed_ms: float = Field(ge=0.0)


class RlmQueryRequest(BaseModel):
    """The body of ``POST /rlm/query``."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    question: str = Field(min_length=1)
    project: str | None = None
    node_ids: tuple[str, ...] = ()
    manual_ids: tuple[str, ...] = ()
    max_depth: int | None = Field(default=None, ge=1, le=3)
    max_subcalls: int | None = Field(default=None, ge=1, le=12)
    sub_provider: str | None = None
    sub_model: str | None = None
    sub_endpoint: str | None = None
    sub_credential_name: str | None = None


class RlmQueryResponse(BaseModel):
    """Bounded RLM research response carrying grounded answer, citations, and execution tree."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    question: str
    answer: str
    citations: tuple[RlmCitation, ...]
    trace: RlmTraceNode
    stats: RlmExecutionStats
