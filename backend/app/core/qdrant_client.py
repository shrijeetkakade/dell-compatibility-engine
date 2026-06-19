# ═══════════════════════════════════════════════════════════
# Dell Compatibility Engine — Qdrant Vector Store Client
# ═══════════════════════════════════════════════════════════

from __future__ import annotations

import structlog
from qdrant_client import AsyncQdrantClient
from qdrant_client.models import (
    Distance,
    PointStruct,
    VectorParams,
    Filter,
    FieldCondition,
    MatchValue,
    SearchParams,
)

from app.core.config import get_settings

logger = structlog.get_logger()
settings = get_settings()

_client: AsyncQdrantClient | None = None


async def get_qdrant() -> AsyncQdrantClient:
    """Get or create Qdrant async client singleton."""
    global _client
    if _client is None:
        _client = AsyncQdrantClient(
            host=settings.qdrant_host,
            port=settings.qdrant_port,
            timeout=30,
        )
        logger.info("qdrant_connected", host=settings.qdrant_host, port=settings.qdrant_port)
    return _client


async def close_qdrant() -> None:
    """Close Qdrant client."""
    global _client
    if _client is not None:
        await _client.close()
        _client = None
        logger.info("qdrant_disconnected")


async def ensure_collection(
    collection_name: str | None = None,
    vector_size: int | None = None,
) -> None:
    """Ensure a Qdrant collection exists."""
    client = await get_qdrant()
    name = collection_name or settings.qdrant_collection
    size = vector_size or settings.qdrant_vector_size

    collections = await client.get_collections()
    existing = [c.name for c in collections.collections]

    if name not in existing:
        await client.create_collection(
            collection_name=name,
            vectors_config=VectorParams(
                size=size,
                distance=Distance.COSINE,
            ),
        )
        logger.info("qdrant_collection_created", collection=name, vector_size=size)


async def upsert_vectors(
    points: list[PointStruct],
    collection_name: str | None = None,
) -> None:
    """Upsert vectors into Qdrant."""
    client = await get_qdrant()
    name = collection_name or settings.qdrant_collection
    await client.upsert(collection_name=name, points=points)


async def search_vectors(
    query_vector: list[float],
    limit: int = 10,
    score_threshold: float = 0.7,
    filter_conditions: dict | None = None,
    collection_name: str | None = None,
) -> list[dict]:
    """Search for similar vectors."""
    client = await get_qdrant()
    name = collection_name or settings.qdrant_collection

    search_filter = None
    if filter_conditions:
        must = [
            FieldCondition(key=k, match=MatchValue(value=v))
            for k, v in filter_conditions.items()
        ]
        search_filter = Filter(must=must)

    results = await client.search(
        collection_name=name,
        query_vector=query_vector,
        limit=limit,
        score_threshold=score_threshold,
        query_filter=search_filter,
        search_params=SearchParams(hnsw_ef=128, exact=False),
    )

    return [
        {
            "id": str(hit.id),
            "score": hit.score,
            "payload": hit.payload,
        }
        for hit in results
    ]
