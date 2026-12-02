from __future__ import annotations

from fastapi import APIRouter, BackgroundTasks, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from apps.api.auth.deps import get_current_user
from apps.api.db.base import get_session
from apps.api.db.models.user import User
from apps.api.knowledge.schemas import (
    KnowledgeAskRequest,
    KnowledgeAskResponse,
    KnowledgeDirectoryListing,
    KnowledgeFileResponse,
    KnowledgeInsightsResponse,
    KnowledgeScanCreate,
    KnowledgeScanResponse,
    KnowledgeSearchRequest,
    KnowledgeSearchResponse,
    KnowledgeSourceCreate,
    KnowledgeSourceResponse,
)
from apps.api.knowledge.service import knowledge_service

router = APIRouter(prefix="/api/v1/knowledge", tags=["knowledge"])


@router.get("/sources", response_model=list[KnowledgeSourceResponse])
async def sources(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> list[KnowledgeSourceResponse]:
    return await knowledge_service.sources(session, current_user.id)


@router.get("/directories", response_model=KnowledgeDirectoryListing)
async def directories(
    path: str | None = Query(default=None),
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> KnowledgeDirectoryListing:
    return await knowledge_service.browse_directories(path)


@router.post("/sources")
async def save_source(
    payload: KnowledgeSourceCreate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> dict:
    return await knowledge_service.save_source(session, current_user.id, payload)


@router.post("/scans", status_code=status.HTTP_202_ACCEPTED)
async def create_scan(
    payload: KnowledgeScanCreate,
    background: BackgroundTasks,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> KnowledgeScanResponse:
    job = await knowledge_service.create_scan(session, current_user.id, payload)
    background.add_task(knowledge_service.run_scan, job.id)
    return KnowledgeScanResponse(
        id=job.id, status=job.status, counts=job.counts_json, error_code=job.error_code
    )


@router.get("/scans/{job_id}", response_model=KnowledgeScanResponse)
async def scan_status(
    job_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> KnowledgeScanResponse:
    return await knowledge_service.scan_status(session, current_user.id, job_id)


@router.get("/files", response_model=list[KnowledgeFileResponse])
async def files(
    source_id: int | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> list[KnowledgeFileResponse]:
    return await knowledge_service.files(
        session, current_user.id, source_id=source_id, status=status_filter
    )


@router.post("/search", response_model=KnowledgeSearchResponse)
async def search(
    payload: KnowledgeSearchRequest,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> KnowledgeSearchResponse:
    return await knowledge_service.search(session, current_user.id, payload)


@router.post("/ask", response_model=KnowledgeAskResponse)
async def ask(
    payload: KnowledgeAskRequest,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> KnowledgeAskResponse:
    return await knowledge_service.ask(session, current_user.id, payload)


@router.get("/insights", response_model=KnowledgeInsightsResponse)
async def insights(
    window_days: int = Query(default=14, ge=1, le=365),
    llm: bool = Query(default=False),
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> KnowledgeInsightsResponse:
    return await knowledge_service.insights(
        session, current_user.id, window_days=window_days, use_llm=llm
    )
