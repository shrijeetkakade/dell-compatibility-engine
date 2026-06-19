import asyncio
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.core.database import engine
from app.graph.neo4j_client import graph_db
from app.core.qdrant_client import get_qdrant
import structlog

logger = structlog.get_logger()

async def check_health():
    print("Running Full Health Check...")
    healthy = True
    
    # 1. PostgreSQL
    try:
        from sqlalchemy import text
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
            print("[OK] PostgreSQL Connected")
    except Exception as e:
        print(f"[ERROR] PostgreSQL Failed: {e}")
        healthy = False

    # 2. Neo4j
    try:
        await graph_db.connect()
        await graph_db.execute_read("RETURN 1")
        print("[OK] Neo4j Connected")
    except Exception as e:
        print(f"[ERROR] Neo4j Failed: {e}")
        healthy = False

    # 3. Qdrant
    try:
        client = await get_qdrant()
        collections = await client.get_collections()
        print(f"[OK] Qdrant Connected (Collections: {len(collections.collections)})")
    except Exception as e:
        print(f"[ERROR] Qdrant Failed: {e}")
        healthy = False
        
    if healthy:
        print("\n=> System is HEALTHY and READY")
        sys.exit(0)
    else:
        print("\n=> System is UNHEALTHY. Check logs.")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(check_health())
