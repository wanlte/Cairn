from __future__ import annotations

from fastapi import APIRouter, BackgroundTasks, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from apps.api.auth.deps import get_current_user
from apps.api.db.base import get_session
from apps.api.db.models.user import User
from apps.api.errors import AppError
from apps.api.ingestion.local.service import local_scan_service
from apps.api.ingestion.schemas import (
    IngestCommitRequest,
    IngestionPreview,
    IngestPreviewRequest,
    LocalCommitRequest,
    LocalScanRequest,
    LocalSourceRequest,
    ShareLinkPreviewRequest,
    SourceType,
)
from apps.api.ingestion.service import ingestion_service

router = APIRouter(prefix="/api/v1/ingestion", tags=["ingestion"])


@router.post("/preview", response_model=IngestionPreview)
async def preview(
    payload: IngestPreviewRequest,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> IngestionPreview:
    return ingestion_service.preview(current_user.id, payload)


@router.post("/commit")
async def commit(
    payload: IngestCommitRequest,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> dict:
    result = await ingestion_service.commit(session, current_user.id, payload)
    await session.commit()
    return result


@router.get("/conversations")
async def list_conversations(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> dict:
    return {"items": await ingestion_service.list_conversations(session, current_user.id)}


@router.get("/conversations/{conversation_id}")
async def get_conversation(
    conversation_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> dict:
    return await ingestion_service.get_conversation(session, current_user.id, conversation_id)


@router.get("/local/sources")
async def local_sources(
    session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)
) -> list[dict]:
    return await local_scan_service.sources(session, current_user.id)


@router.post("/local/sources")
async def save_local_source(
    payload: LocalSourceRequest,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> dict:
    return await local_scan_service.save_source(
        session, current_user.id, payload.source_kind, payload.root_path, payload.is_enabled
    )


@router.post("/local/scans", status_code=status.HTTP_202_ACCEPTED)
async def create_local_scan(
    payload: LocalScanRequest,
    background: BackgroundTasks,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> dict:
    job = await local_scan_service.create_scan(
        session, current_user.id, payload.source_id, payload.mode
    )
    background.add_task(local_scan_service.run_scan, job.id)
    return {"id": job.id, "status": job.status, "counts": job.counts_json}


@router.get("/local/scans/{job_id}")
async def local_scan_status(
    job_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> dict:
    job = await local_scan_service._job(session, current_user.id, job_id)
    return {
        "id": job.id,
        "status": job.status,
        "counts": job.counts_json,
        "error_code": job.error_code,
    }


@router.post("/local/scans/{job_id}/retry", status_code=status.HTTP_202_ACCEPTED)
async def retry_local_scan(
    job_id: int,
    background: BackgroundTasks,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> dict:
    job = await local_scan_service._job(session, current_user.id, job_id)
    if job.status in {"queued", "running"}:
        raise AppError("VALIDATION_ERROR", "任务正在运行", 409)
    job.status = "queued"
    job.error_code = None
    await session.commit()
    background.add_task(local_scan_service.run_scan, job.id)
    return {"id": job.id, "status": job.status}


@router.get("/local/scans/{job_id}/candidates")
async def local_scan_candidates(
    job_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> dict:
    return {"items": await local_scan_service.candidates(session, current_user.id, job_id)}


@router.get("/local/candidates/{candidate_id}/preview", response_model=IngestionPreview)
async def local_candidate_preview(
    candidate_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> IngestionPreview:
    return IngestionPreview(
        **await local_scan_service.candidate_preview(session, current_user.id, candidate_id)
    )


@router.post("/local/commits")
async def commit_local_candidates(
    payload: LocalCommitRequest,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> dict:
    return {
        "items": await local_scan_service.commit(
            session, current_user.id, payload.scan_job_id, payload.candidate_ids
        )
    }


@router.post("/share-link/preview", response_model=IngestionPreview)
async def share_link_preview(
    payload: ShareLinkPreviewRequest,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> IngestionPreview:
    from apps.api.ingestion.collectors.share_link import ShareLinkCollector

    items = await ShareLinkCollector().collect(payload.url)
    return ingestion_service.preview_from_items(
        current_user.id, items, payload.url, SourceType.MARKDOWN
    )
