from __future__ import annotations

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from apps.api.db.base import SessionLocal
from apps.api.db.models.local_source import LocalScanCandidate
from apps.api.errors import AppError
from apps.api.ingestion.schemas import IngestCommitRequest, RawItem
from apps.api.ingestion.service import IngestionService


async def commit_candidates(
    session: AsyncSession,
    user_id: int,
    job_id: int,
    candidate_ids: list[int],
    ingestion: IngestionService,
) -> list[dict]:
    results = []
    for candidate_id in candidate_ids:
        row = await session.get(LocalScanCandidate, candidate_id)
        if not row or row.scan_job_id != job_id or not row.preview_json:
            results.append(
                {
                    "candidate_id": candidate_id,
                    "status": "failed",
                    "error_code": "CANDIDATE_NOT_FOUND",
                }
            )
            continue
        try:
            items = [RawItem(**item) for item in row.preview_json["items"]]
            preview = ingestion.preview_from_items(user_id, items, f"local:{row.source_key}")
            async with SessionLocal() as write_session:
                result = await ingestion.commit(
                    write_session,
                    user_id,
                    IngestCommitRequest(preview_id=preview.preview_id, corrections=[]),
                )
            results.append(
                {
                    "candidate_id": candidate_id,
                    "status": "duplicate" if result["duplicate"] else "committed",
                    **result,
                }
            )
        except IntegrityError:
            results.append({"candidate_id": candidate_id, "status": "duplicate"})
        except AppError as exc:
            results.append(
                {"candidate_id": candidate_id, "status": "failed", "error_code": exc.code}
            )
    return results
