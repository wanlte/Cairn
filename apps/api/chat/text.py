from __future__ import annotations

import json
import re

_REPLY_KEYS = ("reply", "content", "text", "answer")
_FENCED_JSON = re.compile(r"^```(?:json)?\s*\n?([\s\S]*?)\n?```$", re.IGNORECASE)


def normalize_chat_reply(text: str) -> str:
    """剥离模型偶发的 JSON 外壳，保留其中的自然语言回复。"""
    if not text:
        return text
    stripped = text.strip()
    fenced = _FENCED_JSON.match(stripped)
    candidate = fenced.group(1).strip() if fenced else stripped
    if not (candidate.startswith("{") and candidate.endswith("}")):
        return text
    try:
        data = json.loads(candidate)
    except (TypeError, ValueError):
        return text
    if not isinstance(data, dict):
        return text
    for key in _REPLY_KEYS:
        value = data.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return text
