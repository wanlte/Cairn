from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from apps.api.errors import AppError
from apps.api.ingestion.schemas import RawItem, Role, TimePrecision


def _content(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return "\n".join(
            part.get("text", "")
            for part in value
            if isinstance(part, dict) and part.get("type") == "text"
        )
    return ""


def decode_jsonl(path: Path) -> list[RawItem]:
    items: list[RawItem] = []
    with path.open(encoding="utf-8") as stream:
        for index, line in enumerate(stream):
            try:
                event = json.loads(line)
            except json.JSONDecodeError as exc:
                raise AppError("DECODE_CORRUPT", f"第 {index + 1} 行不是有效 JSON") from exc
            role = event.get("role") or event.get("type")
            if role not in {"user", "assistant"}:
                continue
            content = _content(event.get("content") or event.get("message"))
            if not content.strip():
                continue
            raw_time = event.get("timestamp") or event.get("created_at") or event.get("createdAt")
            timestamp = None
            precision = TimePrecision.INFERRED
            if isinstance(raw_time, str):
                try:
                    timestamp = datetime.fromisoformat(raw_time)
                    precision = TimePrecision.HIGH
                except ValueError:
                    pass
            items.append(
                RawItem(
                    source_item_id=f"line-{index + 1}",
                    role=Role(role),
                    content=content,
                    timestamp=timestamp,
                    time_precision=precision,
                    confidence=0.8,
                    metadata={"preserve_orphan": True},
                )
            )
    if not items:
        raise AppError("DECODE_EMPTY", "没有可识别的 user/assistant 消息")
    return items


def decode(path: Path, source_kind: str) -> list[RawItem]:
    if source_kind == "dsh":
        raise AppError("DECODE_UNVERIFIED", "DSH 消息结构尚未通过真实样本验证", 422)
    return decode_jsonl(path)
