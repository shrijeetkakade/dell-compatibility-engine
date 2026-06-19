# ═══════════════════════════════════════════════════════════
# Dell Compatibility Engine — Neo4j Connection Manager
# ═══════════════════════════════════════════════════════════

from __future__ import annotations

import structlog
from neo4j import AsyncGraphDatabase, AsyncDriver, AsyncSession

from app.core.config import get_settings

logger = structlog.get_logger()
settings = get_settings()

_driver: AsyncDriver | None = None


async def get_neo4j_driver() -> AsyncDriver:
    """Get or create Neo4j async driver singleton."""
    global _driver
    if _driver is None:
        _driver = AsyncGraphDatabase.driver(
            settings.neo4j_uri,
            auth=(settings.neo4j_user, settings.neo4j_password),
            max_connection_pool_size=50,
            connection_timeout=30,
        )
        await _driver.verify_connectivity()
        logger.info("neo4j_connected", uri=settings.neo4j_uri)
    return _driver


async def get_neo4j_session() -> AsyncSession:
    """Get a Neo4j async session."""
    driver = await get_neo4j_driver()
    return driver.session(database="neo4j")


async def close_neo4j() -> None:
    """Close Neo4j driver."""
    global _driver
    if _driver is not None:
        await _driver.close()
        _driver = None
        logger.info("neo4j_disconnected")


async def execute_cypher(query: str, parameters: dict | None = None) -> list[dict]:
    """Execute a Cypher query and return results as list of dicts."""
    driver = await get_neo4j_driver()
    async with driver.session(database="neo4j") as session:
        result = await session.run(query, parameters or {})
        records = await result.data()
        return records


async def execute_cypher_write(query: str, parameters: dict | None = None) -> None:
    """Execute a write Cypher query."""
    driver = await get_neo4j_driver()
    async with driver.session(database="neo4j") as session:
        await session.run(query, parameters or {})
