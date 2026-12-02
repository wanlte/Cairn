from __future__ import annotations

import json
import re
from collections import Counter
from datetime import UTC, datetime, timedelta

import jieba
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from apps.api.db.models.knowledge import KnowledgeChunk, KnowledgeFile
from apps.api.gateway.metering import session_meter
from apps.api.gateway.schemas import GatewayOptions, GatewayRequest
from apps.api.gateway.service import ModelGateway

_STOPWORDS = {
    "the",
    "and",
    "for",
    "with",
    "that",
    "this",
    "are",
    "was",
    "were",
    "have",
    "has",
    "from",
    "not",
    "but",
    "you",
    "your",
    "our",
    "可以",
    "一个",
    "就是",
    "什么",
    "怎么",
    "这个",
    "那个",
    "我们",
    "你们",
    "他们",
    "已经",
    "还是",
    "因为",
    "所以",
    "但是",
    "如果",
    "然后",
    "真的",
    "现在",
    "知道",
    "觉得",
    "感觉",
}
_TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z0-9_\-]{1,}|[\u4e00-\u9fff]{2,}")


def _tokens(text: str) -> list[str]:
    words = [word.strip().lower() for word in jieba.cut(text)]
    result: list[str] = []
    for word in words:
        if not word or word in _STOPWORDS:
            continue
        if _TOKEN_RE.fullmatch(word):
            result.append(word)
    return result


def _top_terms(counter: Counter, limit: int) -> list[dict]:
    return [
        {"term": term, "count": count}
        for term, count in counter.most_common(limit)
    ]


async def aggregate(
    session: AsyncSession, user_id: int, window_days: int = 14
) -> dict:
    now = datetime.now(UTC)
    recent_start = now - timedelta(days=window_days)
    previous_start = now - timedelta(days=window_days * 2)

    file_count = (
        await session.execute(
            select(func.count())
            .select_from(KnowledgeFile)
            .where(KnowledgeFile.user_id == user_id)
        )
    ).scalar_one()

    chunk_count = (
        await session.execute(
            select(func.count())
            .select_from(KnowledgeChunk)
            .where(KnowledgeChunk.user_id == user_id)
        )
    ).scalar_one()

    recent_rows = (
        await session.execute(
            select(KnowledgeChunk.content)
            .where(
                KnowledgeChunk.user_id == user_id,
                KnowledgeChunk.created_at >= recent_start,
            )
        )
    ).scalars().all()

    previous_rows = (
        await session.execute(
            select(KnowledgeChunk.content)
            .where(
                KnowledgeChunk.user_id == user_id,
                KnowledgeChunk.created_at >= previous_start,
                KnowledgeChunk.created_at < recent_start,
            )
        )
    ).scalars().all()

    recent_counter: Counter = Counter()
    for content in recent_rows:
        recent_counter.update(_tokens(content))

    previous_counter: Counter = Counter()
    for content in previous_rows:
        previous_counter.update(_tokens(content))

    overall_counter = recent_counter + previous_counter

    rising: list[dict] = []
    for term, recent_count in recent_counter.most_common(200):
        previous_count = previous_counter.get(term, 0)
        if recent_count > previous_count:
            rising.append(
                {"term": term, "recent": recent_count, "previous": previous_count}
            )
    rising.sort(key=lambda item: (item["recent"] - item["previous"]), reverse=True)

    return {
        "window_days": window_days,
        "totals": {"files": file_count, "chunks": chunk_count},
        "recent_top_terms": _top_terms(recent_counter, 15),
        "recurring_terms": _top_terms(overall_counter, 15),
        "rising_terms": rising[:15],
    }


async def polish(
    gateway: ModelGateway,
    session: AsyncSession,
    user_id: int,
    stats: dict,
) -> str:
    response = await gateway.complete(
        GatewayRequest(
            task="knowledge_insights",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "你是个人成长教练。只基于给定统计结果，用 3-5 句话生成简洁、"
                        "客观的中文洞察，指出用户最近在关注什么、反复出现什么、哪些"
                        "主题在上升。不要编造统计里没有的数字或事实。"
                    ),
                },
                {
                    "role": "user",
                    "content": json.dumps(stats, ensure_ascii=False),
                },
            ],
            options=GatewayOptions(temperature=0.2),
            user_id=user_id,
        ),
        meter=session_meter(session),
    )
    return response.content.strip()
