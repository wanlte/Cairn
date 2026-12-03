from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from datetime import UTC, datetime

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from apps.api.db.base import SessionLocal
from apps.api.db.models.knowledge import (
    KnowledgeChunk,
    KnowledgeFile,
    KnowledgeScanJob,
    KnowledgeSource,
)
from apps.api.db.models.profile import ProfileClaim, ProfileSnapshot
from apps.api.errors import AppError
from apps.api.gateway.factory import build_gateway_for_user
from apps.api.gateway.metering import session_meter
from apps.api.gateway.schemas import GatewayOptions, GatewayRequest
from apps.api.knowledge import insights as knowledge_insights
from apps.api.knowledge.indexer import embed_texts
from apps.api.knowledge.parsers import chunk_text, parse_to_text
from apps.api.knowledge.scanner import discover, list_directories as browse_directories, validate_root
from apps.api.knowledge.schemas import (
    KnowledgeAskRequest,
    KnowledgeAskResponse,
    KnowledgeDirectoryListing,
    KnowledgeFileResponse,
    KnowledgeInsightsResponse,
    KnowledgeScanCreate,
    KnowledgeScanResponse,
    KnowledgeSearchItem,
    KnowledgeSearchRequest,
    KnowledgeSearchResponse,
    KnowledgeSourceCreate,
    KnowledgeSourceResponse,
)
from apps.api.retrieval.bm25 import BM25

RRF_K = 60
EMBED_BATCH_LIMIT = 5000
SNIPPET_CHARS = 200


class KnowledgeService:
    @staticmethod
    def _default_counts() -> dict[str, int]:
        return {
            "discovered": 0,
            "unchanged": 0,
            "parsed": 0,
            "failed": 0,
            "chunks": 0,
            "embedded": 0,
        }

    async def sources(self, session: AsyncSession, user_id: int) -> list[KnowledgeSourceResponse]:
        rows = (
            (
                await session.execute(
                    select(KnowledgeSource)
                    .where(KnowledgeSource.user_id == user_id)
                    .order_by(KnowledgeSource.id)
                )
            )
            .scalars()
            .all()
        )
        file_rows = (
            await session.execute(
                select(KnowledgeFile.source_id, func.count())
                .where(KnowledgeFile.user_id == user_id)
                .group_by(KnowledgeFile.source_id)
            )
        ).all()
        file_counts = {row[0]: row[1] for row in file_rows}

        chunk_rows = (
            await session.execute(
                select(KnowledgeFile.source_id, func.count())
                .join(KnowledgeChunk, KnowledgeChunk.file_id == KnowledgeFile.id)
                .where(KnowledgeFile.user_id == user_id)
                .group_by(KnowledgeFile.source_id)
            )
        ).all()
        chunk_counts = {row[0]: row[1] for row in chunk_rows}

        return [
            KnowledgeSourceResponse(
                id=row.id,
                root_path=row.root_path,
                is_enabled=row.is_enabled,
                last_scan_at=row.last_scan_at,
                file_count=file_counts.get(row.id, 0),
                chunk_count=chunk_counts.get(row.id, 0),
            )
            for row in rows
        ]

    async def browse_directories(self, root: str | None) -> KnowledgeDirectoryListing:
        return KnowledgeDirectoryListing(**browse_directories(root))

    async def save_source(
        self, session: AsyncSession, user_id: int, payload: KnowledgeSourceCreate
    ) -> dict:
        validate_root(payload.root_path)
        row = (
            await session.execute(
                select(KnowledgeSource).where(
                    KnowledgeSource.user_id == user_id,
                    KnowledgeSource.root_path == payload.root_path,
                )
            )
        ).scalar_one_or_none()
        if row:
            row.is_enabled = payload.is_enabled
        else:
            row = KnowledgeSource(
                user_id=user_id,
                root_path=payload.root_path,
                is_enabled=payload.is_enabled,
            )
            session.add(row)
        await session.commit()
        await session.refresh(row)
        return {"id": row.id, "root_path": row.root_path, "is_enabled": row.is_enabled}

    async def create_scan(
        self, session: AsyncSession, user_id: int, payload: KnowledgeScanCreate
    ) -> KnowledgeScanJob:
        source = await session.get(KnowledgeSource, payload.source_id)
        if not source or source.user_id != user_id:
            raise AppError("KNOWLEDGE_SOURCE_NOT_FOUND", "来源不存在", 404)
        if not source.is_enabled:
            raise AppError("KNOWLEDGE_SOURCE_DISABLED", "来源已关闭", 422)
        validate_root(source.root_path)
        job = KnowledgeScanJob(
            user_id=user_id,
            source_id=source.id,
            status="queued",
            mode=payload.mode,
            counts_json=self._default_counts(),
        )
        session.add(job)
        await session.commit()
        await session.refresh(job)
        return job

    async def _job(self, session: AsyncSession, user_id: int, job_id: int) -> KnowledgeScanJob:
        row = await session.get(KnowledgeScanJob, job_id)
        if not row or row.user_id != user_id:
            raise AppError("KNOWLEDGE_SCAN_NOT_FOUND", "扫描任务不存在", 404)
        return row

    async def scan_status(
        self, session: AsyncSession, user_id: int, job_id: int
    ) -> KnowledgeScanResponse:
        job = await self._job(session, user_id, job_id)
        return KnowledgeScanResponse(
            id=job.id,
            status=job.status,
            counts=job.counts_json,
            error_code=job.error_code,
        )

    async def run_scan(self, job_id: int) -> None:
        async with SessionLocal() as session:
            job = await session.get(KnowledgeScanJob, job_id)
            if not job:
                return
            source = await session.get(KnowledgeSource, job.source_id)
            if not source:
                return
            job.status = "running"
            counts = self._default_counts()
            await session.commit()

            try:
                root = validate_root(source.root_path)
                files = discover(root)
                counts["discovered"] = len(files)

                existing = {
                    row.source_key: row
                    for row in (
                        await session.execute(
                            select(KnowledgeFile).where(
                                KnowledgeFile.source_id == source.id
                            )
                        )
                    )
                    .scalars()
                    .all()
                }

                gateway = None
                try:
                    gateway, *_ = await build_gateway_for_user(session, job.user_id)
                except AppError:
                    gateway = None

                for item in files:
                    row = existing.get(item.source_key)
                    if (
                        job.mode == "incremental"
                        and row
                        and row.file_fingerprint == item.fingerprint
                    ):
                        counts["unchanged"] += 1
                        continue
                    try:
                        text = parse_to_text(item.path, item.file_type)
                        chunks = chunk_text(text, item.file_type)
                    except AppError as exc:
                        counts["failed"] += 1
                        await self._upsert_failed(
                            session, job, source, item, row, exc.code
                        )
                        continue
                    if not chunks:
                        counts["failed"] += 1
                        await self._upsert_failed(
                            session, job, source, item, row, "EMPTY_FILE"
                        )
                        continue

                    if row:
                        await session.execute(
                            delete(KnowledgeChunk).where(
                                KnowledgeChunk.file_id == row.id
                            )
                        )
                        await session.flush()
                        row.file_fingerprint = item.fingerprint
                        row.file_size = item.size
                        row.title = item.rel_path
                        row.status = "indexed"
                        row.error_code = None
                        row.chunk_count = len(chunks)
                        row.updated_at = datetime.now(UTC)
                    else:
                        row = KnowledgeFile(
                            source_id=source.id,
                            user_id=job.user_id,
                            rel_path=item.rel_path,
                            source_key=item.source_key,
                            file_type=item.file_type,
                            file_fingerprint=item.fingerprint,
                            file_size=item.size,
                            title=item.rel_path,
                            status="indexed",
                            chunk_count=len(chunks),
                        )
                        session.add(row)
                        await session.flush()
                        existing[item.source_key] = row

                    for seq, content in enumerate(chunks):
                        session.add(
                            KnowledgeChunk(
                                file_id=row.id,
                                user_id=job.user_id,
                                seq=seq,
                                content=content,
                                content_hash=hashlib.sha256(content.encode("utf-8")).hexdigest(),
                                char_count=len(content),
                            )
                        )
                    counts["parsed"] += 1
                    counts["chunks"] += len(chunks)

                await session.flush()
                await self._embed_pending(session, job.user_id, source.id, gateway, counts)

                job.status = "partially_succeeded" if counts["failed"] else "succeeded"
            except AppError as exc:
                job.status, job.error_code = "failed", exc.code
            except OSError:
                job.status, job.error_code = "failed", "KNOWLEDGE_PATH_NOT_FOUND"

            job.counts_json = counts
            job.finished_at = datetime.now(UTC)
            source.last_scan_at = job.finished_at
            await session.commit()

    async def _upsert_failed(
        self,
        session: AsyncSession,
        job: KnowledgeScanJob,
        source: KnowledgeSource,
        item,
        row: KnowledgeFile | None,
        error_code: str,
    ) -> None:
        if row:
            row.status = "failed"
            row.error_code = error_code
            row.updated_at = datetime.now(UTC)
        else:
            session.add(
                KnowledgeFile(
                    source_id=source.id,
                    user_id=job.user_id,
                    rel_path=item.rel_path,
                    source_key=item.source_key,
                    file_type=item.file_type,
                    file_fingerprint=item.fingerprint,
                    file_size=item.size,
                    title=item.rel_path,
                    status="failed",
                    error_code=error_code,
                )
            )
        await session.flush()

    async def _embed_pending(
        self,
        session: AsyncSession,
        user_id: int,
        source_id: int,
        gateway,
        counts: dict[str, int],
    ) -> None:
        if gateway is None:
            return
        rows = (
            (
                await session.execute(
                    select(KnowledgeChunk)
                    .join(KnowledgeFile, KnowledgeChunk.file_id == KnowledgeFile.id)
                    .where(
                        KnowledgeFile.user_id == user_id,
                        KnowledgeFile.source_id == source_id,
                        KnowledgeChunk.embedding.is_(None),
                    )
                    .order_by(KnowledgeChunk.id)
                    .limit(EMBED_BATCH_LIMIT)
                )
            )
            .scalars()
            .all()
        )
        if not rows:
            return
        try:
            vectors = await embed_texts(gateway, [row.content for row in rows])
        except Exception:  # noqa: BLE001 - 向量化失败降级为仅关键词检索
            counts["embedded"] = 0
            return
        for row, vector in zip(rows, vectors, strict=True):
            row.embedding = vector
        counts["embedded"] = len(rows)
        await session.flush()

    async def files(
        self,
        session: AsyncSession,
        user_id: int,
        source_id: int | None = None,
        status: str | None = None,
    ) -> list[KnowledgeFileResponse]:
        stmt = select(KnowledgeFile).where(KnowledgeFile.user_id == user_id)
        if source_id is not None:
            stmt = stmt.where(KnowledgeFile.source_id == source_id)
        if status:
            stmt = stmt.where(KnowledgeFile.status == status)
        rows = (
            (await session.execute(stmt.order_by(KnowledgeFile.id.desc()).limit(500)))
            .scalars()
            .all()
        )
        return [
            KnowledgeFileResponse(
                id=row.id,
                rel_path=row.rel_path,
                file_type=row.file_type,
                title=row.title,
                status=row.status,
                error_code=row.error_code,
                chunk_count=row.chunk_count,
                file_size=row.file_size,
                created_at=row.created_at,
            )
            for row in rows
        ]

    async def _provider(self, session: AsyncSession, user_id: int, request):
        gateway, *_ = await build_gateway_for_user(
            session, user_id, **request.gateway_kwargs()
        )
        if not gateway.providers:
            raise AppError("KNOWLEDGE_NO_PROVIDER", "没有可用的模型凭证", 400)
        return gateway, gateway.providers[0]

    async def search(
        self, session: AsyncSession, user_id: int, request: KnowledgeSearchRequest
    ) -> KnowledgeSearchResponse:
        if request.source_ids is not None and not request.source_ids:
            return KnowledgeSearchResponse(
                query=request.query, items=[], used_vector=False, used_bm25=False
            )
        stmt = (
            select(
                KnowledgeChunk.id,
                KnowledgeChunk.content,
                KnowledgeChunk.embedding,
                KnowledgeFile.id,
                KnowledgeFile.source_id,
                KnowledgeFile.rel_path,
                KnowledgeFile.file_type,
            )
            .join(KnowledgeFile, KnowledgeChunk.file_id == KnowledgeFile.id)
            .where(KnowledgeFile.user_id == user_id)
        )
        if request.file_type:
            stmt = stmt.where(KnowledgeFile.file_type == request.file_type)
        if request.source_ids is not None:
            stmt = stmt.where(KnowledgeFile.source_id.in_(request.source_ids))
        rows = (await session.execute(stmt)).all()
        if not rows:
            return KnowledgeSearchResponse(
                query=request.query, items=[], used_vector=False, used_bm25=False
            )

        by_id = {
            row[0]: {
                "content": row[1],
                "embedding": row[2],
                "file_id": row[3],
                "source_id": row[4],
                "rel_path": row[5],
                "file_type": row[6],
            }
            for row in rows
        }

        bm25_scores: dict[int, float] = {}
        if request.enable_bm25:
            model = BM25()
            model.fit({chunk_id: data["content"] for chunk_id, data in by_id.items()})
            bm25_scores = model.scores(request.query)

        vector_scores: dict[int, float] = {}
        used_vector = False
        if request.enable_vector and any(data["embedding"] is not None for data in by_id.values()):
            gateway, provider = await self._provider(session, user_id, request)
            query_vector = (await provider.embed([request.query]))[0]
            vector_stmt = (
                select(
                    KnowledgeChunk.id,
                    KnowledgeChunk.embedding.cosine_distance(query_vector).label("distance"),
                )
                .join(KnowledgeFile, KnowledgeChunk.file_id == KnowledgeFile.id)
                .where(
                    KnowledgeFile.user_id == user_id,
                    KnowledgeChunk.embedding.is_not(None),
                )
                .order_by("distance")
                .limit(request.candidate_k)
            )
            if request.file_type:
                vector_stmt = vector_stmt.where(KnowledgeFile.file_type == request.file_type)
            if request.source_ids is not None:
                vector_stmt = vector_stmt.where(KnowledgeFile.source_id.in_(request.source_ids))
            vector_rows = (await session.execute(vector_stmt)).all()
            vector_scores = {
                chunk_id: max(0.0, 1.0 - float(distance))
                for chunk_id, distance in vector_rows
            }
            used_vector = True

        fused: dict[int, float] = defaultdict(float)
        for source_scores in (bm25_scores, vector_scores):
            ordered = sorted(source_scores.items(), key=lambda item: item[1], reverse=True)
            for rank, (chunk_id, _score) in enumerate(ordered[: request.candidate_k], start=1):
                fused[chunk_id] += 1.0 / (RRF_K + rank)

        ordered_ids = sorted(fused, key=lambda item: fused[item], reverse=True)[: request.top_k]
        items = [
            KnowledgeSearchItem(
                chunk_id=chunk_id,
                file_id=by_id[chunk_id]["file_id"],
                source_id=by_id[chunk_id]["source_id"],
                rel_path=by_id[chunk_id]["rel_path"],
                file_type=by_id[chunk_id]["file_type"],
                score=round(fused[chunk_id], 6),
                snippet=by_id[chunk_id]["content"][:SNIPPET_CHARS],
            )
            for chunk_id in ordered_ids
        ]
        return KnowledgeSearchResponse(
            query=request.query,
            items=items,
            used_vector=used_vector,
            used_bm25=request.enable_bm25,
        )

    async def ask(
        self, session: AsyncSession, user_id: int, request: KnowledgeAskRequest
    ) -> KnowledgeAskResponse:
        search_result = await self.search(session, user_id, request)
        gateway, _provider = await self._provider(session, user_id, request)

        profile_lines: list[str] = []
        if request.profile_aware:
            snapshot = (
                await session.execute(
                    select(ProfileSnapshot)
                    .where(ProfileSnapshot.user_id == user_id)
                    .order_by(ProfileSnapshot.id.desc())
                    .limit(1)
                )
            ).scalar_one_or_none()
            if snapshot:
                claims = (
                    (
                        await session.execute(
                            select(ProfileClaim).where(
                                ProfileClaim.snapshot_id == snapshot.id,
                                ProfileClaim.is_deleted.is_(False),
                            )
                        )
                    )
                    .scalars()
                    .all()
                )
                profile_lines = [
                    f"[{claim.group_name}] {claim.claim_key}: {claim.value_text}"
                    for claim in claims[:20]
                ]

        context = {
            "query": request.query,
            "profile": profile_lines,
            "chunks": [
                {
                    "chunk_id": item.chunk_id,
                    "rel_path": item.rel_path,
                    "snippet": item.snippet,
                }
                for item in search_result.items
            ],
        }
        response = await gateway.complete(
            GatewayRequest(
                task="knowledge_ask",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "你是个人知识库助手。只基于给定 chunks 与 profile 回答，"
                            "引用来源 rel_path。证据不足时明确说不知道，不要编造。"
                        ),
                    },
                    {
                        "role": "user",
                        "content": json.dumps(context, ensure_ascii=False),
                    },
                ],
                options=GatewayOptions(),
                user_id=user_id,
            ),
            meter=session_meter(session),
        )
        return KnowledgeAskResponse(
            answer=response.content,
            sources=search_result.items,
            profile_used=bool(profile_lines),
        )

    async def insights(
        self,
        session: AsyncSession,
        user_id: int,
        window_days: int,
        use_llm: bool,
    ) -> KnowledgeInsightsResponse:
        stats = await knowledge_insights.aggregate(session, user_id, window_days)
        summary: str | None = None
        if use_llm:
            gateway, *_ = await build_gateway_for_user(session, user_id)
            if gateway.providers:
                summary = await knowledge_insights.polish(gateway, session, user_id, stats)
        return KnowledgeInsightsResponse(window_days=window_days, stats=stats, summary=summary)


knowledge_service = KnowledgeService()
