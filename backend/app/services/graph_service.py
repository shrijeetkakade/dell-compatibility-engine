import structlog
from typing import Dict, Any
from app.graph.graph_builder import graph_builder
from app.graph.conflict_detector import conflict_detector
from app.graph.dependency_analyzer import dependency_analyzer
from app.graph.path_analyzer import path_analyzer

logger = structlog.get_logger()

class GraphService:
    async def build_graph(self, extracted_rules: Dict[str, Any]) -> Dict[str, str]:
        """Build graph from extracted rules."""
        await graph_builder.build_from_rules(extracted_rules)
        return {"status": "success", "message": "Graph successfully built/updated from rules."}

    async def get_conflicts(self, target_state: Dict[str, Any]) -> Dict[str, Any]:
        """Check for conflicts in a target state."""
        conflicts = await conflict_detector.detect_conflicts(target_state)
        return {"conflicts": [c.model_dump() for c in conflicts]}

    async def get_dependencies(self, component_id: str) -> Dict[str, Any]:
        """Get dependencies for a component."""
        return await dependency_analyzer.analyze_dependencies(component_id)

    async def get_path(self, start_node: str, end_node: str) -> Dict[str, Any]:
        """Find a path between two nodes."""
        path_result = await path_analyzer.find_path(start_node, end_node)
        return path_result.model_dump()

graph_service = GraphService()
