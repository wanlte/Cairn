from __future__ import annotations

import html
import json
from typing import Any

from fastapi import APIRouter, BackgroundTasks, Depends, Query
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from apps.api.auth.deps import get_current_user
from apps.api.db.base import get_session
from apps.api.db.models.export_job import VaultExportJob
from apps.api.db.models.user import User
from apps.api.errors import AppError
from apps.api.exports.schemas import ExportResponse, VaultExportRequest
from apps.api.exports.vault import vault_service
from apps.api.planning.service import planning_service
from apps.api.profile.service import profile_service
from apps.api.review.service import review_service

router = APIRouter(prefix="/api/v1/exports", tags=["exports"])

_TITLES = {"profile": "成长画像", "review": "复盘报告", "plan": "行动规划"}


def _markdown(data: dict[str, Any], depth: int = 1) -> str:
    lines: list[str] = []
    for key, value in data.items():
        if isinstance(value, dict):
            lines.append(f"{'#' * min(6, depth)} {key}")
            lines.append(_markdown(value, depth + 1))
        elif isinstance(value, list):
            lines.append(f"{'#' * min(6, depth)} {key}")
            for item in value:
                if isinstance(item, dict):
                    lines.append(_markdown(item, depth + 1))
                    lines.append("---")
                else:
                    lines.append(f"- {item}")
        else:
            lines.append(f"- **{key}**：{value}")
    return "\n".join(line for line in lines if line)


async def _load(session: AsyncSession, user_id: int, kind: str) -> dict[str, Any]:
    if kind == "profile":
        return (await profile_service.get_current(session, user_id)).model_dump(mode="json")
    if kind == "review":
        return (await review_service.latest_report(session, user_id)).model_dump(mode="json")
    if kind == "plan":
        return (await planning_service.get_current(session, user_id)).model_dump(mode="json")
    raise AppError("EXPORT_KIND_INVALID", "不知道要导出什么", 400, retryable=False)


@router.post("/vault/build", status_code=202)
async def build_vault(
    payload: VaultExportRequest,
    background: BackgroundTasks,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> dict:
    job = VaultExportJob(
        user_id=current_user.id, status="queued", options_json=payload.model_dump()
    )
    session.add(job)
    await session.commit()
    await session.refresh(job)
    background.add_task(vault_service.build, job.id)
    return {"id": job.id, "status": job.status}


@router.get("/vault/jobs/{job_id}")
async def vault_status(
    job_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> dict:
    job = await vault_service.owned_job(session, current_user.id, job_id)
    return {
        "id": job.id,
        "status": job.status,
        "file_count": job.file_count,
        "file_size": job.file_size,
        "error_code": job.error_code,
        "expires_at": job.expires_at.isoformat() if job.expires_at else None,
    }


@router.get("/vault/jobs/{job_id}/download")
async def vault_download(
    job_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> FileResponse:
    path = await vault_service.download(session, current_user.id, job_id)
    return FileResponse(path, media_type="application/zip", filename=f"cairn-vault-{job_id}.zip")


@router.get("/vault/jobs/{job_id}/files")
async def vault_files(
    job_id: int,
    preview_path: str | None = Query(default=None, max_length=512),
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> dict:
    import zipfile

    path = await vault_service.download(session, current_user.id, job_id)
    with zipfile.ZipFile(path) as archive:
        names = sorted(name for name in archive.namelist() if not name.endswith("/"))
        if preview_path:
            target = f"cairn-vault/{preview_path.removeprefix('cairn-vault/')}"
            if target not in names:
                raise AppError("VALIDATION_ERROR", "文件不存在", 404)
            return {"preview": archive.read(target).decode("utf-8", errors="replace")[:100_000]}
    return {
        "files": [
            {"path": name.removeprefix("cairn-vault/"), "bytes": archive.getinfo(name).file_size}
            for name in names
        ]
    }


@router.get("/{kind}", response_model=ExportResponse)
async def export_data(
    kind: str,
    format: str = Query(default="json", pattern="^(json|md|html)$"),
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> ExportResponse:
    if kind not in _TITLES:
        raise AppError("EXPORT_KIND_INVALID", "不知道要导出什么", 400, retryable=False)
    data = await _load(session, current_user.id, kind)
    title = _TITLES[kind]

    if format == "json":
        content = json.dumps(data, ensure_ascii=False, indent=2)
    elif format == "md":
        content = f"# {title}\n\n{_markdown(data)}"
    else:
        printable = json.dumps(data, ensure_ascii=False, indent=2)
        content = (
            "<!doctype html><html lang='zh'><head><meta charset='utf-8'>"
            f"<title>{html.escape(title)}</title>"
            "<style>body{font-family:'PingFang SC',sans-serif;max-width:760px;margin:40px auto;line-height:1.7;color:#172033}"
            "pre{white-space:pre-wrap;font-size:13px}</style></head><body>"
            f"<h1>{html.escape(title)}</h1><pre>{html.escape(printable)}</pre></body></html>"
        )
    return ExportResponse(
        kind=kind,
        format=format,
        filename=f"cairn-{kind}.{('md' if format == 'md' else 'html' if format == 'html' else 'json')}",
        content=content,
    )
