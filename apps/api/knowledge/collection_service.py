from __future__ import annotations

from collections import defaultdict
from datetime import datetime

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from apps.api.db.models.knowledge import (
    KnowledgeCollection,
    KnowledgeCollectionSource,
    KnowledgeSource,
)
from apps.api.errors import AppError
from apps.api.knowledge.schemas import (
    KnowledgeCollectionCreate,
    KnowledgeCollectionResponse,
    KnowledgeCollectionUpdate,
)


class KnowledgeCollectionService:
    def _response(
        self,
        row: KnowledgeCollection,
        source_ids: list[int],
    ) -> KnowledgeCollectionResponse:
        created_at: datetime | None = getattr(row, "created_at", None)
        updated_at: datetime | None = getattr(row, "updated_at", None)
        return KnowledgeCollectionResponse(
            id=row.id,
            name=row.name,
            description=row.description,
            is_default=row.is_default,
            source_ids=source_ids,
            created_at=created_at,
            updated_at=updated_at,
        )

    async def _source_ids(
        self, session: AsyncSession, user_id: int, collection_id: int
    ) -> list[int]:
        rows = await session.execute(
            select(KnowledgeCollectionSource.source_id)
            .where(
                KnowledgeCollectionSource.user_id == user_id,
                KnowledgeCollectionSource.collection_id == collection_id,
            )
            .order_by(KnowledgeCollectionSource.id)
        )
        return list(rows.scalars().all())

    async def _validate_sources(
        self, session: AsyncSession, user_id: int, source_ids: list[int]
    ) -> list[int]:
        unique_ids = list(dict.fromkeys(source_ids))
        if not unique_ids:
            return []
        rows = await session.execute(
            select(KnowledgeSource.id).where(
                KnowledgeSource.user_id == user_id,
                KnowledgeSource.id.in_(unique_ids),
            )
        )
        found = set(rows.scalars().all())
        if len(found) != len(unique_ids):
            raise AppError("KNOWLEDGE_SOURCE_NOT_FOUND", "部分来源不存在", 404)
        return unique_ids

    async def _replace_sources(
        self, session: AsyncSession, user_id: int, collection_id: int, source_ids: list[int]
    ) -> None:
        await session.execute(
            delete(KnowledgeCollectionSource).where(
                KnowledgeCollectionSource.user_id == user_id,
                KnowledgeCollectionSource.collection_id == collection_id,
            )
        )
        for source_id in source_ids:
            session.add(
                KnowledgeCollectionSource(
                    user_id=user_id,
                    collection_id=collection_id,
                    source_id=source_id,
                )
            )
        await session.flush()

    async def _clear_default(self, session: AsyncSession, user_id: int) -> None:
        await session.execute(
            update(KnowledgeCollection)
            .where(KnowledgeCollection.user_id == user_id)
            .values(is_default=False)
        )

    async def _get_row(
        self, session: AsyncSession, user_id: int, collection_id: int
    ) -> KnowledgeCollection:
        row = (
            await session.execute(
                select(KnowledgeCollection).where(
                    KnowledgeCollection.id == collection_id,
                    KnowledgeCollection.user_id == user_id,
                )
            )
        ).scalar_one_or_none()
        if not row:
            raise AppError("KNOWLEDGE_COLLECTION_NOT_FOUND", "命名知识库不存在", 404)
        return row

    async def list_collections(
        self, session: AsyncSession, user_id: int
    ) -> list[KnowledgeCollectionResponse]:
        rows = (
            await session.execute(
                select(KnowledgeCollection)
                .where(KnowledgeCollection.user_id == user_id)
                .order_by(KnowledgeCollection.id)
            )
        ).scalars().all()
        if not rows:
            return []

        source_rows = (
            await session.execute(
                select(
                    KnowledgeCollectionSource.collection_id,
                    KnowledgeCollectionSource.source_id,
                ).where(KnowledgeCollectionSource.user_id == user_id)
            )
        ).all()
        grouped: dict[int, list[int]] = defaultdict(list)
        for collection_id, source_id in source_rows:
            grouped[collection_id].append(source_id)
        return [self._response(row, grouped.get(row.id, [])) for row in rows]

    async def get_collection(
        self, session: AsyncSession, user_id: int, collection_id: int
    ) -> KnowledgeCollectionResponse:
        row = await self._get_row(session, user_id, collection_id)
        return self._response(row, await self._source_ids(session, user_id, row.id))

    async def create_collection(
        self, session: AsyncSession, user_id: int, payload: KnowledgeCollectionCreate
    ) -> KnowledgeCollectionResponse:
        name = payload.name.strip()
        if not name:
            raise AppError("KNOWLEDGE_COLLECTION_NAME_REQUIRED", "知识库名称不能为空", 422)
        source_ids = await self._validate_sources(session, user_id, payload.source_ids)
        existing = (
            await session.execute(
                select(KnowledgeCollection.id)
                .where(KnowledgeCollection.user_id == user_id)
                .limit(1)
            )
        ).scalar_one_or_none()
        is_default = payload.is_default or existing is None
        if is_default:
            await self._clear_default(session, user_id)

        row = KnowledgeCollection(
            user_id=user_id,
            name=name,
            description=payload.description.strip(),
            is_default=is_default,
        )
        session.add(row)
        await session.flush()
        await self._replace_sources(session, user_id, row.id, source_ids)
        await session.commit()
        return await self.get_collection(session, user_id, row.id)

    async def update_collection(
        self,
        session: AsyncSession,
        user_id: int,
        collection_id: int,
        payload: KnowledgeCollectionUpdate,
    ) -> KnowledgeCollectionResponse:
        row = await self._get_row(session, user_id, collection_id)
        if payload.name is not None:
            name = payload.name.strip()
            if not name:
                raise AppError("KNOWLEDGE_COLLECTION_NAME_REQUIRED", "知识库名称不能为空", 422)
            row.name = name
        if payload.description is not None:
            row.description = payload.description.strip()
        if payload.is_default is True:
            await self._clear_default(session, user_id)
            row.is_default = True
        elif payload.is_default is False and row.is_default:
            row.is_default = False
        if payload.source_ids is not None:
            source_ids = await self._validate_sources(session, user_id, payload.source_ids)
            await self._replace_sources(session, user_id, row.id, source_ids)
        await session.commit()
        return await self.get_collection(session, user_id, row.id)

    async def delete_collection(
        self, session: AsyncSession, user_id: int, collection_id: int
    ) -> None:
        row = await self._get_row(session, user_id, collection_id)
        was_default = row.is_default
        await session.execute(
            delete(KnowledgeCollectionSource).where(
                KnowledgeCollectionSource.user_id == user_id,
                KnowledgeCollectionSource.collection_id == collection_id,
            )
        )
        await session.delete(row)
        await session.flush()
        if was_default:
            replacement = (
                await session.execute(
                    select(KnowledgeCollection)
                    .where(KnowledgeCollection.user_id == user_id)
                    .order_by(KnowledgeCollection.id)
                    .limit(1)
                )
            ).scalar_one_or_none()
            if replacement:
                replacement.is_default = True
        await session.commit()

    async def resolve_collection(
        self, session: AsyncSession, user_id: int, collection_id: int | None
    ) -> tuple[KnowledgeCollectionResponse | None, list[int]]:
        if collection_id is not None:
            collection = await self.get_collection(session, user_id, collection_id)
            return collection, collection.source_ids
        row = (
            await session.execute(
                select(KnowledgeCollection)
                .where(
                    KnowledgeCollection.user_id == user_id,
                    KnowledgeCollection.is_default.is_(True),
                )
                .order_by(KnowledgeCollection.id)
                .limit(1)
            )
        ).scalar_one_or_none()
        if not row:
            return None, []
        collection = await self.get_collection(session, user_id, row.id)
        return collection, collection.source_ids


knowledge_collection_service = KnowledgeCollectionService()
