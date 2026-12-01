from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from apps.api.db.models.extraction import Fragment
from apps.api.db.models.ingestion import RawConversation
from apps.api.db.models.review import ReviewItem
from apps.api.insights.service import _labels, _person


async def node_evidence(
    session: AsyncSession,
    user_id: int,
    node_key: str,
    kind: str,
    limit: int,
    cursor: int | None,
) -> dict:
    fragments = (
        (
            await session.execute(
                select(Fragment)
                .where(Fragment.user_id == user_id, Fragment.id > (cursor or 0))
                .order_by(Fragment.id)
            )
        )
        .scalars()
        .all()
    )
    matches = [
        f
        for f in fragments
        if (
            node_key in _labels(f.payload_json)
            if kind == "topic"
            else _person(f.payload_json) == node_key
        )
    ][:limit]
    conversations = {}
    if matches:
        rows = (
            (
                await session.execute(
                    select(RawConversation).where(
                        RawConversation.user_id == user_id,
                        RawConversation.id.in_({f.conversation_id for f in matches}),
                    )
                )
            )
            .scalars()
            .all()
        )
        conversations = {row.id: row for row in rows}
    ids = {f.id for f in matches}
    items = []
    if ids:
        reviews = (
            (
                await session.execute(
                    select(ReviewItem)
                    .where(ReviewItem.user_id == user_id, ReviewItem.report_id > 0)
                    .order_by(ReviewItem.id)
                )
            )
            .scalars()
            .all()
        )
        for review in reviews:
            if ids.intersection(int(x) for x in review.evidence_fragment_ids if str(x).isdigit()):
                items.append(
                    {
                        "id": review.id,
                        "report_id": review.report_id,
                        "section": review.section,
                        "payload": review.payload_json,
                    }
                )
    return {
        "items": [
            {
                "fragment_id": f.id,
                "kind": f.kind,
                "payload": f.payload_json,
                "source_ref": conversations[f.conversation_id].source_ref
                if f.conversation_id in conversations
                else "",
                "created_at": f.created_at.isoformat(),
            }
            for f in matches
        ],
        "judgments": items[:limit],
        "next_cursor": matches[-1].id if len(matches) == limit else None,
    }
