from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from apps.api.db.base import SessionLocal
from apps.api.db.models.local_source import (
    LocalScanCandidate,
    LocalScanJob,
    LocalSourceConfig,
    LocalSourceFileState,
)
from apps.api.errors import AppError
from apps.api.ingestion.local.decoders import decode
from apps.api.ingestion.local.discovery import discover, validate_root
from apps.api.ingestion.normalizer import Normalizer
from apps.api.ingestion.schemas import RawItem
from apps.api.ingestion.service import IngestionService

CAPABILITIES = {
    "dsh": ("待验证", "需要含消息事件的真实样本"),
    "generic_jsonl": ("可扫描", "逐行 role/content/timestamp JSONL"),
}


class LocalScanService:
    def __init__(self) -> None:
        self.normalizer = Normalizer()
        self.ingestion = IngestionService()

    @staticmethod
    def _counts(job: LocalScanJob) -> dict[str, int]:
        return {"discovered": 0, "unchanged": 0, "parsed": 0, "failed": 0, "committed": 0}

    async def sources(self, session: AsyncSession, user_id: int) -> list[dict]:
        rows = (
            (
                await session.execute(
                    select(LocalSourceConfig)
                    .where(LocalSourceConfig.user_id == user_id)
                    .order_by(LocalSourceConfig.id)
                )
            )
            .scalars()
            .all()
        )
        configured = {row.source_kind: row for row in rows}
        result = []
        for kind, (status, note) in CAPABILITIES.items():
            row = configured.get(kind)
            result.append(
                {
                    "id": row.id if row else None,
                    "source_kind": kind,
                    "root_path": row.root_path if row else None,
                    "is_enabled": row.is_enabled if row else False,
                    "capability_status": status,
                    "note": note,
                    "last_scan_at": row.last_scan_at.isoformat()
                    if row and row.last_scan_at
                    else None,
                }
            )
        return result

    async def save_source(
        self,
        session: AsyncSession,
        user_id: int,
        source_kind: str,
        root_path: str,
        is_enabled: bool,
    ) -> dict:
        if source_kind not in CAPABILITIES:
            raise AppError("VALIDATION_ERROR", "不支持的来源", 422)
        validate_root(root_path)
        row = (
            await session.execute(
                select(LocalSourceConfig).where(
                    LocalSourceConfig.user_id == user_id,
                    LocalSourceConfig.source_kind == source_kind,
                )
            )
        ).scalar_one_or_none()
        if row:
            row.root_path, row.is_enabled = root_path, is_enabled
        else:
            row = LocalSourceConfig(
                user_id=user_id, source_kind=source_kind, root_path=root_path, is_enabled=is_enabled
            )
            session.add(row)
        await session.commit()
        await session.refresh(row)
        return {"id": row.id, "root_path": row.root_path, "is_enabled": row.is_enabled}

    async def create_scan(
        self, session: AsyncSession, user_id: int, source_id: int, mode: str
    ) -> LocalScanJob:
        source = await self._source(session, user_id, source_id)
        if not source.is_enabled:
            raise AppError("LOCAL_SOURCE_DISABLED", "来源已关闭", 422)
        validate_root(source.root_path)
        job = LocalScanJob(
            user_id=user_id,
            source_id=source_id,
            mode=mode,
            status="queued",
            counts_json=self._counts(None),
        )
        session.add(job)
        await session.commit()
        await session.refresh(job)
        return job

    async def _source(
        self, session: AsyncSession, user_id: int, source_id: int
    ) -> LocalSourceConfig:
        row = await session.get(LocalSourceConfig, source_id)
        if not row or row.user_id != user_id:
            raise AppError("LOCAL_PATH_NOT_FOUND", "来源不存在", 404)
        return row

    @staticmethod
    async def _job(session: AsyncSession, user_id: int, job_id: int) -> LocalScanJob:
        row = await session.get(LocalScanJob, job_id)
        if not row or row.user_id != user_id:
            raise AppError("SCAN_JOB_NOT_FOUND", "扫描任务不存在", 404)
        return row

    async def run_scan(self, job_id: int) -> None:
        async with SessionLocal() as session:
            job = await session.get(LocalScanJob, job_id)
            if not job:
                return
            source = await session.get(LocalSourceConfig, job.source_id)
            job.status = "running"
            counts = self._counts(job)
            await session.commit()
            try:
                root = validate_root(source.root_path)
                files = discover(root, source.source_kind)
                counts["discovered"] = len(files)
                rows = (
                    (
                        await session.execute(
                            select(LocalSourceFileState).where(
                                LocalSourceFileState.user_id == job.user_id,
                                LocalSourceFileState.source_id == job.source_id,
                            )
                        )
                    )
                    .scalars()
                    .all()
                )
                previous = {row.source_key: row for row in rows}
                existing_candidates = {
                    row.source_key: row
                    for row in (
                        await session.execute(
                            select(LocalScanCandidate).where(
                                LocalScanCandidate.scan_job_id == job.id
                            )
                        )
                    )
                    .scalars()
                    .all()
                }
                for item in files:
                    if (
                        job.mode == "incremental"
                        and item.key in previous
                        and previous[item.key].file_fingerprint == item.fingerprint
                    ):
                        counts["unchanged"] += 1
                        continue
                    candidate = existing_candidates.get(item.key)
                    if candidate is None:
                        candidate = LocalScanCandidate(scan_job_id=job.id, source_key=item.key)
                        session.add(candidate)
                    candidate.file_fingerprint = item.fingerprint
                    candidate.file_size = item.size
                    candidate.status = "parsed"
                    candidate.error_code = None
                    candidate.preview_json = None
                    try:
                        items = decode(item.path, source.source_kind)
                        conversation = self.normalizer.normalize(
                            raw_text="\n".join(f"[{x.role}] {x.content}" for x in items),
                            items=items,
                            source_type="local_session",
                            source_ref=f"{source.source_kind}:{item.key}",
                        )
                        candidate.title = conversation.title
                        candidate.session_at = conversation.captured_at
                        candidate.turn_count = len(conversation.turns)
                        candidate.preview_json = conversation.model_dump(mode="json")
                        counts["parsed"] += 1
                    except AppError as exc:
                        candidate.status, candidate.error_code = "failed", exc.code
                        counts["failed"] += 1
                    state = previous.get(item.key)
                    if state:
                        state.file_fingerprint = item.fingerprint
                    else:
                        session.add(
                            LocalSourceFileState(
                                user_id=job.user_id,
                                source_id=job.source_id,
                                source_key=item.key,
                                file_fingerprint=item.fingerprint,
                            )
                        )
                job.status = "partially_succeeded" if counts["failed"] else "succeeded"
            except AppError as exc:
                job.status, job.error_code = "failed", exc.code
            except OSError:
                job.status, job.error_code = "failed", "LOCAL_PATH_NOT_FOUND"
            job.counts_json = counts
            job.finished_at = datetime.now(UTC)
            source.last_scan_at = job.finished_at
            await session.commit()

    async def candidates(self, session: AsyncSession, user_id: int, job_id: int) -> list[dict]:
        await self._job(session, user_id, job_id)
        rows = (
            (
                await session.execute(
                    select(LocalScanCandidate)
                    .where(LocalScanCandidate.scan_job_id == job_id)
                    .order_by(LocalScanCandidate.id)
                )
            )
            .scalars()
            .all()
        )
        return [self._candidate(row) for row in rows]

    @staticmethod
    def _candidate(row: LocalScanCandidate) -> dict:
        return {
            "id": row.id,
            "source_key": row.source_key,
            "title": row.title or row.source_key,
            "session_at": row.session_at.isoformat() if row.session_at else None,
            "turn_count": row.turn_count,
            "file_size": row.file_size,
            "status": row.status,
            "error_code": row.error_code,
        }

    async def candidate_preview(
        self, session: AsyncSession, user_id: int, candidate_id: int
    ) -> dict:
        row = await session.get(LocalScanCandidate, candidate_id)
        if not row:
            raise AppError("SCAN_JOB_NOT_FOUND", "候选不存在", 404)
        await self._job(session, user_id, row.scan_job_id)
        if not row.preview_json:
            raise AppError(row.error_code or "DECODE_CORRUPT", "该文件无法预览", 422)
        items = [RawItem(**x) for x in row.preview_json["items"]]
        return self.ingestion.preview_from_items(
            user_id, items, f"local:{row.source_key}"
        ).model_dump(mode="json")

    async def commit(
        self, session: AsyncSession, user_id: int, job_id: int, candidate_ids: list[int]
    ) -> list[dict]:
        from apps.api.ingestion.local.committer import commit_candidates

        await self._job(session, user_id, job_id)
        return await commit_candidates(session, user_id, job_id, candidate_ids, self.ingestion)


local_scan_service = LocalScanService()
