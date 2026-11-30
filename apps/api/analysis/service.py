from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.attributes import flag_modified

from apps.api.db.models.analysis import AnalysisAppeal, DesirabilityFlag
from apps.api.db.models.extraction import Fragment
from apps.api.db.models.review import ReviewItem
from apps.api.errors import AppError
from apps.api.review.schemas import (
    AppealResponse,
    DesirabilityFlagResponse,
    EvidenceChainResponse,
    EvidenceStep,
)

_SOCIAL_PATTERNS: tuple[tuple[str, float], ...] = (
    ("其实我更想", 0.45),
    ("说出来有点", 0.4),
    ("大家都觉得", 0.4),
    ("别人都说", 0.4),
    ("按理说", 0.35),
    ("照理", 0.35),
    ("正常来说", 0.3),
    ("理性上", 0.3),
    ("应该", 0.2),
    ("不得不", 0.2),
    ("情绪上", 0.2),
    ("必须", 0.15),
)


def _text_of(payload: dict[str, Any] | None) -> str:
    if not payload:
        return ""
    return " ".join(str(value) for value in payload.values() if isinstance(value, str))


def _score_signals(text: str) -> tuple[float, list[str]]:
    hits = [(word, weight) for word, weight in _SOCIAL_PATTERNS if word in text]
    if not hits:
        return 0.0, []
    return round(min(1.0, sum(weight for _, weight in hits)), 2), [word for word, _ in hits]


_EXPLANATIONS: tuple[tuple[str, str], ...] = (
    ("其实我更想", "你把真实偏好放在了让步句里，容易被前面的客套带过去。"),
    ("说出来有点", "这句话前面加了铺垫，可能不是你最直接的判断。"),
    ("大家都觉得", "这里借用了多数人的看法，自己的判断还不够清楚。"),
    ("别人都说", "这里借用了别人的看法，自己的判断还不够清楚。"),
    ("按理说", "这是按常理推出来的说法，不等于你真的这么选。"),
    ("照理", "这是按常理推出来的说法，不等于你真的这么选。"),
    ("正常来说", "这是常规下的判断，你可能还有更具体的例外。"),
    ("理性上", "你把理性判断和真实感受分开写了，值得再对一对。"),
    ("情绪上", "你把理性判断和真实感受分开写了，值得再对一对。"),
    ("应该", "这里用了“应该”，更像是外部期待而不是你的选择。"),
    ("不得不", "这里用了“不得不”，你的选择空间可能比写出来的更大。"),
    ("必须", "这里用了“必须”，可以再想想是不是真的没有别的选择。"),
)

_PROMPTS: tuple[tuple[str, str], ...] = (
    ("其实我更想", "把“其实我更想”后面的话单独留下来，那可能是你真正的判断。"),
    ("说出来有点", "去掉前面的铺垫，直接写出你最想说的那句。"),
    ("大家都觉得", "先不看别人怎么想，你自己会怎么选？"),
    ("别人都说", "先不看别人怎么想，你自己会怎么选？"),
    ("按理说", "把“按理说”换成“我会”，这句话还成立吗？"),
    ("照理", "把“照理”换成“我会”，这句话还成立吗？"),
    ("正常来说", "补一个你自己的例外情况，看看结论会不会变。"),
    ("理性上", "理性和感受不一致时，你更想按哪个来？"),
    ("情绪上", "理性和感受不一致时，你更想按哪个来？"),
    ("应该", "把“应该”换成“我愿意”，这句话还成立吗？"),
    ("不得不", "如果这件事可以不做，你还会选它吗？"),
    ("必须", "把“必须”换成“我选择”，再读一遍看看感觉。"),
)


def _match_message(patterns: tuple[tuple[str, str], ...], signals: list[str]) -> str:
    for word, text in patterns:
        if word in signals:
            return text
    return "这里的表达更像在说别人的期待，可以再写一遍你自己的判断。"


def _excerpt(text: str, signals: list[str], limit: int = 120) -> str:
    if not text:
        return ""
    if not signals:
        return text[:limit]
    positions = [text.find(word) for word in signals if text.find(word) >= 0]
    if not positions:
        return text[:limit]
    start = max(0, min(positions) - 24)
    end = min(len(text), max(positions) + 48)
    raw = text[start:end].strip()
    prefix = "…" if start > 0 else ""
    suffix = "…" if end < len(text) or len(raw) > limit else ""
    return f"{prefix}{raw[:limit]}{suffix}"


class AnalysisService:
    async def detect_desirability(
        self,
        session: AsyncSession,
        user_id: int,
        fragments: list[Fragment],
    ) -> list[DesirabilityFlagResponse]:
        """标记那些更像‘应该怎么说’而不是‘真实怎么想’的记录。"""
        results: list[DesirabilityFlagResponse] = []
        for fragment in fragments:
            text = _text_of(fragment.payload_json)
            score, signals = _score_signals(text)
            if not signals:
                continue
            excerpt = _excerpt(text, signals)
            why = _match_message(_EXPLANATIONS, signals)
            prompt = _match_message(_PROMPTS, signals)
            existing = (
                await session.execute(
                    select(DesirabilityFlag).where(
                        DesirabilityFlag.user_id == user_id,
                        DesirabilityFlag.fragment_id == fragment.id,
                    )
                )
            ).scalar_one_or_none()
            if existing:
                existing.score = score
                existing.signals_json = signals
                flag_modified(existing, "signals_json")
            else:
                existing = DesirabilityFlag(
                    user_id=user_id,
                    fragment_id=fragment.id,
                    score=score,
                    signals_json=signals,
                )
                session.add(existing)
            results.append(
                DesirabilityFlagResponse(
                    fragment_id=fragment.id,
                    score=score,
                    signals=signals,
                    summary=why,
                    excerpt=excerpt,
                    why=why,
                    prompt=prompt,
                )
            )
        await session.flush()
        return results

    async def list_desirability(
        self, session: AsyncSession, user_id: int
    ) -> list[DesirabilityFlagResponse]:
        rows = (
            await session.execute(
                select(DesirabilityFlag)
                .where(DesirabilityFlag.user_id == user_id)
                .order_by(DesirabilityFlag.score.desc())
            )
        ).scalars().all()
        if not rows:
            return []
        fragment_ids = [row.fragment_id for row in rows]
        fragments = (
            await session.execute(
                select(Fragment).where(
                    Fragment.user_id == user_id,
                    Fragment.id.in_(fragment_ids),
                )
            )
        ).scalars().all()
        text_by_id = {fragment.id: _text_of(fragment.payload_json) for fragment in fragments}
        results: list[DesirabilityFlagResponse] = []
        for row in rows:
            signals = row.signals_json or []
            text = text_by_id.get(row.fragment_id, "")
            why = _match_message(_EXPLANATIONS, signals)
            results.append(
                DesirabilityFlagResponse(
                    fragment_id=row.fragment_id,
                    score=float(row.score),
                    signals=signals,
                    summary=why,
                    excerpt=_excerpt(text, signals),
                    why=why,
                    prompt=_match_message(_PROMPTS, signals),
                )
            )
        return results

    async def submit_appeal(
        self,
        session: AsyncSession,
        user_id: int,
        item_id: int,
        reason: str,
    ) -> AppealResponse:
        item = await session.get(ReviewItem, item_id)
        if not item or item.user_id != user_id:
            raise AppError("REVIEW_ITEM_NOT_FOUND", "这条结论不存在", 404, retryable=False)
        existing = (
            await session.execute(
                select(AnalysisAppeal).where(AnalysisAppeal.item_id == item_id)
            )
        ).scalar_one_or_none()
        if existing and existing.status == "PENDING":
            raise AppError("APPEAL_PENDING", "这条结论已经在复核中", 409, retryable=False)
        if existing:
            existing.reason = reason.strip()
            existing.status = "PENDING"
            existing.resolution_note = None
            existing.resolved_at = None
        else:
            existing = AnalysisAppeal(
                user_id=user_id,
                item_id=item_id,
                reason=reason.strip(),
                status="PENDING",
            )
            session.add(existing)
        item.appeal_status = "PENDING"
        await session.flush()
        return self._appeal_response(existing)

    async def list_appeals(
        self, session: AsyncSession, user_id: int, status: str | None = None
    ) -> list[AppealResponse]:
        stmt = select(AnalysisAppeal).where(AnalysisAppeal.user_id == user_id)
        if status:
            stmt = stmt.where(AnalysisAppeal.status == status)
        rows = (
            await session.execute(stmt.order_by(AnalysisAppeal.created_at.desc()))
        ).scalars().all()
        return [self._appeal_response(row) for row in rows]

    async def resolve_appeal(
        self,
        session: AsyncSession,
        user_id: int,
        appeal_id: int,
        decision: str,
        note: str | None,
    ) -> AppealResponse:
        appeal = await session.get(AnalysisAppeal, appeal_id)
        if not appeal or appeal.user_id != user_id:
            raise AppError("APPEAL_NOT_FOUND", "找不到这次申诉", 404, retryable=False)
        appeal.status = decision
        appeal.resolution_note = note
        appeal.resolved_at = datetime.now(UTC)
        item = await session.get(ReviewItem, appeal.item_id)
        if item:
            item.appeal_status = decision
        await session.flush()
        return self._appeal_response(appeal)

    @staticmethod
    def _appeal_response(appeal: AnalysisAppeal) -> AppealResponse:
        return AppealResponse(
            id=appeal.id,
            item_id=appeal.item_id,
            reason=appeal.reason,
            status=appeal.status,
            resolution_note=appeal.resolution_note,
            created_at=appeal.created_at,
            resolved_at=appeal.resolved_at,
        )

    async def evidence_chain(
        self, session: AsyncSession, user_id: int, item_id: int
    ) -> EvidenceChainResponse:
        item = await session.get(ReviewItem, item_id)
        if not item or item.user_id != user_id:
            raise AppError("REVIEW_ITEM_NOT_FOUND", "这条结论不存在", 404, retryable=False)
        evidence: list[EvidenceStep] = []
        if item.evidence_fragment_ids:
            rows = (
                await session.execute(
                    select(Fragment).where(
                        Fragment.user_id == user_id,
                        Fragment.id.in_(item.evidence_fragment_ids),
                    )
                )
            ).scalars().all()
            evidence = [
                EvidenceStep(
                    fragment_id=row.id,
                    kind=row.kind,
                    payload=row.payload_json or {},
                )
                for row in rows
            ]
        payload = item.payload_json or {}
        conclusion = str(
            payload.get("reason")
            or payload.get("my_judgment")
            or payload.get("new_belief")
            or item.verdict
            or item.section
        )
        return EvidenceChainResponse(
            item_id=item.id,
            section=item.section,
            conclusion=conclusion,
            reasoning_chain=item.reasoning_chain_json or [],
            confidence_low=float(item.confidence_low) if item.confidence_low is not None else None,
            confidence_high=float(item.confidence_high) if item.confidence_high is not None else None,
            conflicts_with=item.conflict_with_json or [],
            appeal_status=item.appeal_status,
            evidence=evidence,
        )


analysis_service = AnalysisService()
