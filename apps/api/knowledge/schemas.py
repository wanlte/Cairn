from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from apps.api.gateway.credential_selection import CredentialSelection


class KnowledgeSourceCreate(BaseModel):
    root_path: str = Field(min_length=1, max_length=1024)
    is_enabled: bool = True


class KnowledgeSourceResponse(BaseModel):
    id: int
    root_path: str
    is_enabled: bool
    last_scan_at: datetime | None = None
    file_count: int = 0
    chunk_count: int = 0


class KnowledgeDirectoryEntry(BaseModel):
    name: str
    path: str


class KnowledgeDirectoryListing(BaseModel):
    current: str
    parent: str | None = None
    entries: list[KnowledgeDirectoryEntry]
    truncated: bool = False


class KnowledgeScanCreate(BaseModel):
    source_id: int
    mode: str = Field(default="incremental", pattern="^(incremental|full)$")


class KnowledgeScanResponse(BaseModel):
    id: int
    status: str
    counts: dict[str, int]
    error_code: str | None = None


class KnowledgeFileResponse(BaseModel):
    id: int
    rel_path: str
    file_type: str
    title: str
    status: str
    error_code: str | None = None
    chunk_count: int = 0
    file_size: int = 0
    created_at: datetime | None = None


class KnowledgeSearchRequest(CredentialSelection):
    query: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=10, ge=1, le=100)
    candidate_k: int = Field(default=50, ge=1, le=500)
    file_type: str | None = None
    enable_vector: bool = True
    enable_bm25: bool = True


class KnowledgeSearchItem(BaseModel):
    chunk_id: int
    file_id: int
    rel_path: str
    file_type: str
    score: float
    snippet: str


class KnowledgeSearchResponse(BaseModel):
    query: str
    items: list[KnowledgeSearchItem]
    used_vector: bool
    used_bm25: bool


class KnowledgeAskRequest(KnowledgeSearchRequest):
    profile_aware: bool = True


class KnowledgeAskResponse(BaseModel):
    answer: str
    sources: list[KnowledgeSearchItem]
    profile_used: bool


class KnowledgeInsightsResponse(BaseModel):
    window_days: int
    stats: dict
    summary: str | None = None
