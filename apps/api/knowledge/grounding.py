"""知识库引用加载工具：供 review/profile/chat 把 collection_ids 解析为可直接喂给模型的文本片段。"""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from apps.api.db.models.knowledge import (
    KnowledgeChunk,
    KnowledgeCollectionSource,
    KnowledgeFile,
)

DEFAULT_MAX_CHUNKS = 40


async def load_knowledge_refs(
    session: AsyncSession,
    user_id: int,
    collection_ids: list[int] | None,
    max_chunks: int = DEFAULT_MAX_CHUNKS,
) -> list[dict] | None:
    """给定 collection_ids，返回可直接拼进 prompt user payload 的知识分块。

    返回格式::

        [{"chunk_id": 123, "file_path": ".../notes.md", "seq": 42, "content": "..."}]

    - collection_ids 为空时返回 None；
    - 没有关联 source / file / chunk 时也返回 None；
    - 对知识分块做简单截断，单条最多 500 字，控制 prompt 膨胀。
    """
    if not collection_ids:
        return None

    source_rows = (
        await session.execute(
            select(KnowledgeCollectionSource.source_id).where(
                KnowledgeCollectionSource.collection_id.in_(collection_ids),
                KnowledgeCollectionSource.user_id == user_id,
            )
        )
    ).all()
    source_ids = [row[0] for row in source_rows]
    if not source_ids:
        return None

    file_rows = (
        await session.execute(
            select(KnowledgeFile.id, KnowledgeFile.rel_path).where(
                KnowledgeFile.source_id.in_(source_ids),
                KnowledgeFile.user_id == user_id,
            )
        )
    ).all()
    if not file_rows:
        return None

    file_id_to_path = {row[0]: row[1] for row in file_rows}
    chunk_rows = (
        await session.execute(
            select(KnowledgeChunk.id, KnowledgeChunk.file_id, KnowledgeChunk.seq, KnowledgeChunk.content).where(
                KnowledgeChunk.file_id.in_(list(file_id_to_path.keys())),
                KnowledgeChunk.user_id == user_id,
            ).order_by(KnowledgeChunk.id).limit(max_chunks)
        )
    ).all()
    if not chunk_rows:
        return None

    refs: list[dict] = []
    for chunk_id, file_id, seq, content in chunk_rows:
        refs.append(
            {
                "chunk_id": chunk_id,
                "file_path": file_id_to_path.get(file_id, ""),
                "seq": seq,
                "content": content[:500],
            }
        )
    return refs
