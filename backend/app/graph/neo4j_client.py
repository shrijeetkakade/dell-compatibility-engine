import structlog
from typing import List, Dict, Any, Optional
from neo4j import AsyncGraphDatabase, AsyncDriver, AsyncSession
from app.core.config import get_settings

logger = structlog.get_logger()
settings = get_settings()

class GraphDBClient:
    def __init__(self):
        self._driver: Optional[AsyncDriver] = None

    async def connect(self):
        if self._driver is None:
            self._driver = AsyncGraphDatabase.driver(
                settings.neo4j_uri,
                auth=(settings.neo4j_user, settings.neo4j_password),
                max_connection_pool_size=50,
                connection_timeout=30,
            )
            await self._driver.verify_connectivity()
            logger.info("graph_db_connected")

    async def close(self):
        if self._driver:
            await self._driver.close()
            self._driver = None

    async def execute_read(self, query: str, parameters: dict = None) -> List[Dict[str, Any]]:
        await self.connect()
        async with self._driver.session(database="neo4j") as session:
            result = await session.run(query, parameters or {})
            return await result.data()

    async def execute_write(self, query: str, parameters: dict = None) -> List[Dict[str, Any]]:
        await self.connect()
        async with self._driver.session(database="neo4j") as session:
            result = await session.run(query, parameters or {})
            return await result.data()

graph_db = GraphDBClient()
