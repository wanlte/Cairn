from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from apps.api.knowledge.schemas import KnowledgeGroundingInfo
from apps.api.workspace.schemas import WorkspaceFilePayload, WorkspaceModelSelection


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)
    model: WorkspaceModelSelection = Field(default_factory=WorkspaceModelSelection)
    session_id: str | None = Field(default=None, max_length=64)
    files: list[WorkspaceFilePayload] = Field(default_factory=list, max_length=10)
    grounding_mode: Literal["auto", "on", "off"] = "auto"
    knowledge_collection_id: int | None = None


class ChatRedirect(BaseModel):
    redirect: Literal[True] = True
    intent: str
    reason: str


class ChatMetaFrame(BaseModel):
    type: Literal["meta"] = "meta"
    session_id: str


class ChatDeltaFrame(BaseModel):
    type: Literal["delta"] = "delta"
    delta: str


class ChatDoneFrame(BaseModel):
    type: Literal["done"] = "done"
    message_id: int


class ChatErrorFrame(BaseModel):
    type: Literal["error"] = "error"
    message: str
    code: str | None = None


class ChatStageFrame(BaseModel):
    type: Literal["stage"] = "stage"
    stage: str
    label: str
    elapsed_ms: int = 0


class ChatUsageFrame(BaseModel):
    type: Literal["usage"] = "usage"
    calls: int = 1
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    cost_cny: float = 0.0
    latency_ms: int = 0


class ChatSourcesFrame(BaseModel):
    type: Literal["sources"] = "sources"
    grounding: KnowledgeGroundingInfo


ChatFrame = (
    ChatMetaFrame
    | ChatDeltaFrame
    | ChatDoneFrame
    | ChatErrorFrame
    | ChatStageFrame
    | ChatUsageFrame
    | ChatSourcesFrame
)
