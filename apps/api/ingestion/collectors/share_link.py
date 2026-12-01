from __future__ import annotations

import re

from apps.api.errors import AppError
from apps.api.ingestion.schemas import RawItem, Role, TimePrecision
from apps.api.ingestion.web import fetch_url

_ROLE = re.compile(
    r"^\s*(用户|User|You|助手|Assistant|AI)\s*[:：]\s*(.+)$", re.IGNORECASE | re.DOTALL
)


class ShareLinkCollector:
    async def collect(self, url: str) -> list[RawItem]:
        text, notice = await fetch_url(url)
        if not text:
            raise AppError("SHARE_FETCH_FAILED", notice or "链接读取失败，请手动粘贴正文", 422)
        items: list[RawItem] = []
        for line in text.splitlines():
            match = _ROLE.match(line)
            if not match:
                continue
            label, content = match.groups()
            role = Role.USER if label.lower() in {"用户", "user", "you"} else Role.ASSISTANT
            if content.strip():
                items.append(
                    RawItem(
                        source_item_id=f"link-{len(items) + 1}",
                        role=role,
                        content=content.strip(),
                        time_precision=TimePrecision.INFERRED,
                        confidence=0.7,
                    )
                )
        if not any(item.role == Role.ASSISTANT for item in items):
            raise AppError("SHARE_PARSE_FAILED", "未能识别完整对话，请手动导出 MD 或粘贴正文", 422)
        return items
