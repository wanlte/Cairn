from __future__ import annotations

from pydantic import BaseModel


class ExportResponse(BaseModel):
    kind: str
    format: str
    filename: str
    content: str


class VaultExportRequest(BaseModel):
    include_evidence: bool = True
    include_profile: bool = True
    include_reviews: bool = True
    include_actions: bool = True
    include_views: bool = True
    include_json_projection: bool = True
