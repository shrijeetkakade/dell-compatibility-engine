from typing import Dict, Any
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.services.graph_service import graph_service
from app.core.security import get_current_user
from app.graph.neo4j_client import graph_db

router = APIRouter(prefix="/graph", tags=["Knowledge Graph"])

class BuildGraphRequest(BaseModel):
    extracted_rules: Dict[str, Any]

class ConflictRequest(BaseModel):
    target_state: Dict[str, Any]

class DependencyRequest(BaseModel):
    component_id: str

class PathRequest(BaseModel):
    start_node: str
    end_node: str

@router.post("/build")
async def build_graph(
    req: BuildGraphRequest,
    current_user: dict = Depends(get_current_user),
):
    """Build Neo4j graph from extracted rules."""
    return await graph_service.build_graph(req.extracted_rules)

@router.post("/conflicts")
async def check_conflicts(
    req: ConflictRequest,
    current_user: dict = Depends(get_current_user),
):
    """Detect conflicts in a target state."""
    return await graph_service.get_conflicts(req.target_state)

@router.post("/dependencies")
async def get_dependencies(
    req: DependencyRequest,
    current_user: dict = Depends(get_current_user),
):
    """Analyze dependencies for a component."""
    return await graph_service.get_dependencies(req.component_id)

@router.post("/path")
async def get_path(
    req: PathRequest,
    current_user: dict = Depends(get_current_user),
):
    """Find path between two graph nodes."""
    return await graph_service.get_path(req.start_node, req.end_node)

@router.get("/overview")
async def get_graph_overview(
    current_user: dict = Depends(get_current_user),
):
    """Get high-level statistics of the Knowledge Graph."""
    stats = {}
    try:
        # Simple count queries
        node_count = await graph_db.execute_read("MATCH (n) RETURN count(n) as count")
        rel_count = await graph_db.execute_read("MATCH ()-[r]->() RETURN count(r) as count")
        stats["total_nodes"] = node_count[0]["count"] if node_count else 0
        stats["total_relationships"] = rel_count[0]["count"] if rel_count else 0
    except Exception as e:
        stats["error"] = str(e)
    return stats
