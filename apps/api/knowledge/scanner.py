from __future__ import annotations

import hashlib
import os
import string
from dataclasses import dataclass
from pathlib import Path

from apps.api.errors import AppError
from apps.api.knowledge.parsers import classify_file

MAX_FILE_BYTES = 20 * 1024 * 1024
MAX_FILES = 2_000
MAX_TOTAL_BYTES = 500 * 1024 * 1024
MAX_DIRECTORY_ENTRIES = 400

_IGNORED_DIRS = {
    ".git",
    ".hg",
    ".svn",
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    ".idea",
    ".vscode",
    "dist",
    "build",
    ".next",
    ".cache",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "target",
    "vendor",
}


@dataclass(frozen=True)
class DiscoveredFile:
    rel_path: str
    source_key: str
    path: Path
    file_type: str
    size: int
    fingerprint: str


def validate_root(root: str) -> Path:
    if not root or "\x00" in root:
        raise AppError("KNOWLEDGE_PATH_NOT_ALLOWED", "目录不能为空", 422)
    path = Path(root).expanduser()
    if not path.is_absolute():
        raise AppError("KNOWLEDGE_PATH_NOT_ALLOWED", "请填写绝对目录", 422)
    resolved = path.resolve()
    if not resolved.is_dir():
        raise AppError("KNOWLEDGE_PATH_NOT_FOUND", "目录不存在或不可访问", 422)
    return resolved


def list_directories(root: str | None = None) -> dict:
    if root is None or not root.strip():
        if os.name == "nt":
            entries = []
            for letter in string.ascii_uppercase:
                drive = f"{letter}:\\"
                if os.path.isdir(drive):
                    entries.append({"name": drive, "path": str(Path(drive).resolve())})
            return {"current": "", "parent": None, "entries": entries, "truncated": False}
        base = Path("/")
    else:
        base = validate_root(root)

    try:
        children = list(base.iterdir())
    except OSError as exc:
        raise AppError("KNOWLEDGE_PATH_NOT_ACCESSIBLE", "无法读取该目录", 422) from exc

    entries: list[dict[str, str]] = []
    for child in children:
        if child.is_symlink():
            continue
        try:
            if not child.is_dir():
                continue
            entries.append({"name": child.name or str(child), "path": str(child.resolve())})
        except OSError:
            continue
    entries.sort(key=lambda item: item["name"].casefold())
    truncated = len(entries) > MAX_DIRECTORY_ENTRIES
    if truncated:
        entries = entries[:MAX_DIRECTORY_ENTRIES]

    parent = None if base.parent == base else str(base.parent)
    return {
        "current": str(base),
        "parent": parent,
        "entries": entries,
        "truncated": truncated,
    }


def _fingerprint(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def discover(root: Path) -> list[DiscoveredFile]:
    found: list[DiscoveredFile] = []
    total = 0
    for current, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = sorted(
            d
            for d in dirs
            if d not in _IGNORED_DIRS
            and not d.startswith(".")
            and not Path(current, d).is_symlink()
        )
        for name in sorted(files):
            if name.startswith("."):
                continue
            file_type = classify_file(name)
            if file_type is None:
                continue
            path = Path(current, name)
            if path.is_symlink():
                continue
            try:
                stat = path.stat()
            except OSError:
                continue
            size = stat.st_size
            if size > MAX_FILE_BYTES:
                continue
            total += size
            if len(found) >= MAX_FILES or total > MAX_TOTAL_BYTES:
                raise AppError("KNOWLEDGE_SCAN_LIMIT_EXCEEDED", "扫描超出文件数量或大小限制", 413)
            try:
                data = path.read_bytes()
            except OSError:
                continue
            rel_path = path.relative_to(root).as_posix()
            found.append(
                DiscoveredFile(
                    rel_path=rel_path,
                    source_key=rel_path,
                    path=path,
                    file_type=file_type,
                    size=size,
                    fingerprint=_fingerprint(data),
                )
            )
    return found
