from __future__ import annotations

import hashlib
import json
import zipfile
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from apps.api.db.base import SessionLocal
from apps.api.db.models.export_job import VaultExportJob
from apps.api.db.models.extraction import Fragment
from apps.api.db.models.ingestion import RawConversation
from apps.api.db.models.relation import RelationEdge
from apps.api.db.models.review import ActionItem, ReviewItem, ReviewReport
from apps.api.errors import AppError
from apps.api.exports.projections import evidence_files, profile_files
from apps.api.exports.schemas import VaultExportRequest
from apps.api.exports.views import drift_view, graph_view
from apps.api.insights.service import insights_service

ARCHIVE_DIR = Path(__file__).resolve().parents[3] / ".cairn" / "vault"
TTL = timedelta(hours=24)


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, default=str)


def _md_cell(value: Any) -> str:
    return str(value if value is not None else "").replace("|", "\\|").replace("\n", "<br>")


def _wiki(fragment_id: int) -> str:
    return f"[[evidence/{fragment_id}|证据 {fragment_id}]]"


async def build_vault_files(
    session: AsyncSession, user_id: int, options: VaultExportRequest
) -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    fragments = (
        (
            await session.execute(
                select(Fragment).where(Fragment.user_id == user_id).order_by(Fragment.id)
            )
        )
        .scalars()
        .all()
    )
    conversations = (
        (await session.execute(select(RawConversation).where(RawConversation.user_id == user_id)))
        .scalars()
        .all()
    )
    sources = {row.id: row for row in conversations}
    if options.include_evidence:
        files.update(evidence_files(fragments, sources))
    if options.include_profile:
        files.update(await profile_files(session, user_id, options))
    reports = (
        (
            await session.execute(
                select(ReviewReport)
                .where(ReviewReport.user_id == user_id, ReviewReport.is_deleted.is_(False))
                .order_by(ReviewReport.id)
            )
        )
        .scalars()
        .all()
        if options.include_reviews
        else []
    )
    actions: dict[int, ActionItem] = {}
    if options.include_reviews:
        for report in reports:
            items = (
                (
                    await session.execute(
                        select(ReviewItem)
                        .where(ReviewItem.report_id == report.id)
                        .order_by(ReviewItem.id)
                    )
                )
                .scalars()
                .all()
            )
            lines = [
                "---",
                f"review_id: {report.id}",
                f"period: {report.period}",
                "---",
                "",
                f"# 复盘 · {report.period}",
                "",
            ]
            for item in items:
                lines += [f"## {item.section}", "", _json(item.payload_json), ""]
                links = ", ".join(
                    _wiki(int(x)) for x in item.evidence_fragment_ids if str(x).isdigit()
                )
                lines += [f"证据：{links or '无'}", ""]
            files[f"reviews/{report.id}.md"] = ("\n".join(lines) + "\n").encode("utf-8")
    if options.include_actions:
        rows = (
            (
                await session.execute(
                    select(ActionItem).where(ActionItem.user_id == user_id).order_by(ActionItem.id)
                )
            )
            .scalars()
            .all()
        )
        actions = {row.id: row for row in rows}
        lines = [
            "---",
            "type: cairn-actions",
            "---",
            "",
            "# 行动项",
            "",
            "| ID | 行动 | 验证方式 | 状态 | 证据 |",
            "|---|---|---|---|---|",
        ]
        for row in rows:
            links = ", ".join(_wiki(int(x)) for x in row.evidence_fragment_ids if str(x).isdigit())
            lines.append(
                f"| {row.id} | {_md_cell(row.content)} | {_md_cell(row.verification)} | {row.status} | {links} |"
            )
        files["actions.md"] = ("\n".join(lines) + "\n").encode("utf-8")
    if options.include_views:
        edges = (
            (
                await session.execute(
                    select(RelationEdge)
                    .where(RelationEdge.user_id == user_id)
                    .order_by(RelationEdge.id)
                )
            )
            .scalars()
            .all()
        )
        labels = sorted({e.source_label for e in edges} | {e.target_label for e in edges})
        graph = {
            "nodes": [{"id": x, "label": x} for x in labels],
            "links": [
                {"source": e.source_label, "target": e.target_label, "weight": float(e.weight)}
                for e in edges
            ],
        }
        drift = await insights_service.drift_curve(session, user_id)
        graph_html = graph_view(graph)
        drift_html = drift_view(drift.model_dump(mode="json"))
        files["views/graph.html"] = graph_html.encode("utf-8")
        files["views/drift.html"] = drift_html.encode("utf-8")
    if options.include_actions and not options.include_reviews:
        report_ids = set(actions) and {row.report_id for row in actions.values()}
        for report_id in report_ids:
            files.setdefault(
                f"reviews/{report_id}.md",
                (
                    "---\n" + f"review_id: {report_id}\n---\n\n# 复盘\n\n行动项见 [[actions]]。\n"
                ).encode("utf-8"),
            )
    timeline = (
        (
            await session.execute(
                select(RawConversation)
                .where(RawConversation.user_id == user_id)
                .order_by(RawConversation.captured_at)
            )
        )
        .scalars()
        .all()
    )
    lines = [
        "---",
        "type: cairn-timeline",
        "---",
        "",
        "# 时间线",
        "",
        "| 时间 | 标题 | 来源 |",
        "|---|---|---|",
    ]
    for row in timeline:
        lines.append(
            f"| {_md_cell(row.captured_at or '未知')} | {_md_cell(row.title)} | {_md_cell(row.source_type)} |"
        )
    files["timeline.md"] = ("\n".join(lines) + "\n").encode("utf-8")
    manifest = {
        "format_version": 1,
        "generated_at": datetime.now(UTC).isoformat(),
        "entity_counts": {
            "fragments": len(fragments),
            "reviews": len(reports),
            "actions": len(actions),
        },
        "files": [
            {"path": p, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
            for p, b in sorted(files.items())
        ],
    }
    files["manifest.json"] = _json(manifest).encode("utf-8")
    files["README.md"] = (
        "---\ntype: cairn-vault\n---\n\n# Cairn Vault\n\n本文件夹由 Cairn 从 PostgreSQL 事实源单向生成。\n\n- `evidence/`：可追溯证据\n- `profile.md`：成长画像\n- `reviews/`：复盘报告\n- `actions.md`：行动项\n- `timeline.md`：时间线\n- `views/`：离线静态视图\n- `manifest.json`：文件清单与 SHA-256\n\n可使用任意 Markdown 编辑器或 Obsidian 打开。请妥善保管，文件可能包含个人敏感信息。\n"
    ).encode()
    return files


class VaultService:
    async def build(self, job_id: int) -> None:
        async with SessionLocal() as session:
            job = await session.get(VaultExportJob, job_id)
            if not job:
                return
            job.status = "running"
            await session.commit()
            try:
                options = VaultExportRequest(**job.options_json)
                files = await build_vault_files(session, job.user_id, options)
                ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
                path = ARCHIVE_DIR / f"{job.id}-{job.user_id}.zip"
                with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
                    for name, content in sorted(files.items()):
                        archive.writestr(f"cairn-vault/{name}", content)
                job.archive_path = str(path)
                job.file_count, job.file_size = len(files), path.stat().st_size
                job.status = "succeeded"
                job.expires_at = datetime.now(UTC) + TTL
            except Exception:  # noqa: BLE001 - 单个导出任务必须记录失败而非中断服务
                job.status, job.error_code = "failed", "VAULT_BUILD_FAILED"
            await session.commit()

    @staticmethod
    async def owned_job(session: AsyncSession, user_id: int, job_id: int) -> VaultExportJob:
        job = await session.get(VaultExportJob, job_id)
        if not job or job.user_id != user_id:
            raise AppError("SCAN_JOB_NOT_FOUND", "导出任务不存在", 404)
        return job

    @staticmethod
    async def download(session: AsyncSession, user_id: int, job_id: int) -> Path:
        job = await VaultService.owned_job(session, user_id, job_id)
        if job.status != "succeeded" or not job.archive_path:
            raise AppError("VAULT_NOT_READY", "导出尚未完成", 409)
        if not job.expires_at or job.expires_at < datetime.now(UTC):
            raise AppError("VAULT_EXPIRED", "导出已过期，请重新生成", 410)
        path = Path(job.archive_path)
        if not path.is_file():
            raise AppError("VAULT_EXPIRED", "导出文件不存在，请重新生成", 410)
        return path


vault_service = VaultService()
