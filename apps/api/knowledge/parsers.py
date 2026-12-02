from __future__ import annotations

import re
from pathlib import Path

from apps.api.errors import AppError

_TEXT_SUFFIXES = {".md", ".markdown", ".txt"}
_CODE_SUFFIXES = {
    ".py",
    ".js",
    ".ts",
    ".jsx",
    ".tsx",
    ".java",
    ".go",
    ".rs",
    ".c",
    ".cpp",
    ".h",
    ".hpp",
    ".cs",
    ".rb",
    ".php",
    ".sh",
    ".yaml",
    ".yml",
    ".json",
    ".toml",
    ".ini",
    ".sql",
}

MAX_CHUNK_CHARS = 1000
CHUNK_OVERLAP = 120
_CODE_LINES_PER_BLOCK = 80

_BLANK_RE = re.compile(r"\n\s*\n+")


def classify_file(name: str) -> str | None:
    suffix = Path(name).suffix.lower()
    if suffix in _TEXT_SUFFIXES:
        return "txt" if suffix == ".txt" else "md"
    if suffix == ".pdf":
        return "pdf"
    if suffix == ".docx":
        return "docx"
    if suffix in _CODE_SUFFIXES:
        return "code"
    return None


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_bytes().decode("utf-8", errors="replace")


def _pdf_text(path: Path) -> str:
    try:
        import pdfplumber  # type: ignore
    except ImportError as exc:  # pragma: no cover - 依赖缺失时提示
        raise AppError("PDF_PARSER_MISSING", "PDF 解析依赖未安装", 500, retryable=False) from exc
    parts: list[str] = []
    try:
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                text = page.extract_text() or ""
                if text.strip():
                    parts.append(text)
    except Exception as exc:  # noqa: BLE001 - 解析失败按文件失败处理
        raise AppError("PDF_DECODE_FAILED", "PDF 解析失败", 422, retryable=False) from exc
    return "\n".join(parts)


def _docx_text(path: Path) -> str:
    try:
        import docx  # type: ignore
    except ImportError as exc:  # pragma: no cover
        raise AppError("DOCX_PARSER_MISSING", "Word 解析依赖未安装", 500, retryable=False) from exc
    try:
        document = docx.Document(str(path))
    except Exception as exc:  # noqa: BLE001
        raise AppError("DOCX_DECODE_FAILED", "Word 文档解析失败", 422, retryable=False) from exc
    parts = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]
    for table in document.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if cells:
                parts.append(" | ".join(cells))
    return "\n".join(parts)


def parse_to_text(path: Path, file_type: str) -> str:
    if file_type == "pdf":
        return _pdf_text(path)
    if file_type == "docx":
        return _docx_text(path)
    return _read_text(path)


def _split_long(text: str, max_chars: int, overlap: int) -> list[str]:
    if len(text) <= max_chars:
        return [text]
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + max_chars, len(text))
        chunks.append(text[start:end])
        if end >= len(text):
            break
        start = end - overlap
    return chunks


def chunk_text(text: str, file_type: str) -> list[str]:
    text = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    if not text:
        return []

    if file_type == "code":
        lines = text.split("\n")
        blocks: list[str] = []
        for start in range(0, len(lines), _CODE_LINES_PER_BLOCK):
            block = "\n".join(lines[start : start + _CODE_LINES_PER_BLOCK]).strip()
            if block:
                blocks.append(block)
        return blocks

    segments = [part.strip() for part in _BLANK_RE.split(text) if part.strip()]
    chunks: list[str] = []
    buffer = ""
    for segment in segments:
        if len(segment) > MAX_CHUNK_CHARS:
            if buffer:
                chunks.append(buffer)
                buffer = ""
            chunks.extend(_split_long(segment, MAX_CHUNK_CHARS, CHUNK_OVERLAP))
            continue
        candidate = f"{buffer}\n{segment}".strip() if buffer else segment
        if len(candidate) <= MAX_CHUNK_CHARS:
            buffer = candidate
        else:
            chunks.append(buffer)
            buffer = segment
    if buffer:
        chunks.append(buffer)
    return [chunk for chunk in chunks if chunk]
