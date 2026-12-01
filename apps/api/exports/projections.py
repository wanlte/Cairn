from __future__ import annotations

import json
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from apps.api.db.models.extraction import Fragment
from apps.api.db.models.ingestion import RawConversation
from apps.api.db.models.profile import ProfileClaim, ProfileSnapshot
from apps.api.exports.schemas import VaultExportRequest


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, default=str)


def _md_cell(value: Any) -> str:
    return str(value if value is not None else "").replace("|", "\\|").replace("\n", "<br>")


def _wiki(fragment_id: int) -> str:
    return f"[[evidence/{fragment_id}|证据 {fragment_id}]]"


def evidence_files(
    fragments: list[Fragment], sources: dict[int, RawConversation]
) -> dict[str, bytes]:
    files = {}
    for fragment in fragments:
        source = sources.get(fragment.conversation_id)
        body = "\n".join(
            [
                "---",
                f"fragment_id: {fragment.id}",
                f"kind: {fragment.kind}",
                "---",
                "",
                f"# 证据 {fragment.id}",
                "",
                "## 内容",
                "",
                _json(fragment.payload_json),
                "",
                "## 出处",
                "",
                f"- 会话：{source.title if source else fragment.conversation_id}",
                f"- 轮次：{fragment.turn_pair_id}",
                f"- 来源类型：{source.source_type if source else 'unknown'}",
                f"- 来源引用：{source.source_ref if source else ''}",
                "",
            ]
        )
        files[f"evidence/{fragment.id}.md"] = body.encode("utf-8")
    return files


async def profile_files(
    session: AsyncSession, user_id: int, options: VaultExportRequest
) -> dict[str, bytes]:
    snapshots = (
        (
            await session.execute(
                select(ProfileSnapshot)
                .where(ProfileSnapshot.user_id == user_id)
                .order_by(ProfileSnapshot.id)
            )
        )
        .scalars()
        .all()
    )
    latest = snapshots[-1] if snapshots else None
    files = {}
    lines = ["---", "type: cairn-profile", "---", "", "# 成长画像", ""]
    if latest:
        claims = (
            (
                await session.execute(
                    select(ProfileClaim)
                    .where(
                        ProfileClaim.snapshot_id == latest.id, ProfileClaim.is_deleted.is_(False)
                    )
                    .order_by(ProfileClaim.id)
                )
            )
            .scalars()
            .all()
        )
        lines += [f"最近周期：{latest.period}", "", "| 维度 | 结论 | 证据 |", "|---|---|---|"]
        for claim in claims:
            links = ", ".join(
                _wiki(int(x)) for x in claim.evidence_fragment_ids if str(x).isdigit()
            )
            lines.append(
                f"| {_md_cell(claim.group_name)} | {_md_cell(claim.value_text)} | {links} |"
            )
        if options.include_json_projection:
            files["profile.json"] = _json(
                {
                    "snapshot_id": latest.id,
                    "period": latest.period,
                    "claims": [claim.model_dump(mode="json") for claim in claims],
                }
            ).encode("utf-8")
    else:
        lines += ["尚未生成画像。完成复盘后即可导出。"]
    files["profile.md"] = ("\n".join(lines) + "\n").encode("utf-8")
    return files
