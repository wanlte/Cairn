from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass
from pathlib import Path

from apps.api.errors import AppError

MAX_FILE_BYTES = 20 * 1024 * 1024
MAX_FILES = 2_000


@dataclass(frozen=True)
class SourceFile:
    key: str
    path: Path
    size: int
    fingerprint: str


def validate_root(root: str) -> Path:
    if not root or "\x00" in root:
        raise AppError("LOCAL_PATH_NOT_ALLOWED", "目录不能为空", 422)
    path = Path(root).expanduser()
    if not path.is_absolute():
        raise AppError("LOCAL_PATH_NOT_ALLOWED", "请填写绝对目录", 422)
    resolved = path.resolve()
    if not resolved.is_dir():
        raise AppError("LOCAL_PATH_NOT_FOUND", "目录不存在或不可访问", 422)
    return resolved


def discover(root: Path, source_kind: str) -> list[SourceFile]:
    suffix = ".jsonl.zstd" if source_kind == "dsh" else ".jsonl"
    found: list[SourceFile] = []
    total = 0
    for current, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if not Path(current, d).is_symlink())
        for name in sorted(files):
            if not name.endswith(suffix):
                continue
            path = Path(current, name)
            if path.is_symlink():
                continue
            size = path.stat().st_size
            total += size
            if size > MAX_FILE_BYTES or len(found) >= MAX_FILES or total > 500 * 1024 * 1024:
                raise AppError("SCAN_LIMIT_EXCEEDED", "扫描超出文件数量或大小限制", 413)
            digest = hashlib.sha256()
            with path.open("rb") as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(chunk)
            found.append(
                SourceFile(path.relative_to(root).as_posix(), path, size, digest.hexdigest())
            )
    return found
