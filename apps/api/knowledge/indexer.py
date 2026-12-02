from __future__ import annotations

from apps.api.config import get_settings
from apps.api.gateway.service import ModelGateway

EMBED_BATCH = 32


def _normalize_vector(values: list[float], dim: int) -> list[float]:
    if len(values) > dim:
        return values[:dim]
    if len(values) < dim:
        return values + [0.0] * (dim - len(values))
    return values


async def embed_texts(gateway: ModelGateway, texts: list[str]) -> list[list[float]]:
    """批量生成向量；任何一批失败都会抛出，由调用方决定是否降级。"""
    if not texts:
        return []
    settings = get_settings()
    provider = gateway.providers[0]
    vectors: list[list[float]] = []
    for offset in range(0, len(texts), EMBED_BATCH):
        batch = texts[offset : offset + EMBED_BATCH]
        vectors.extend(
            _normalize_vector(vector, settings.embedding_dim)
            for vector in await provider.embed(batch)
        )
    return vectors
