import structlog
from typing import List, Dict, Any
from app.graph.neo4j_client import graph_db

logger = structlog.get_logger()

class DependencyAnalyzer:
    async def analyze_dependencies(self, component_id: str) -> Dict[str, Any]:
        """Analyze required dependencies for a given component."""
        logger.info("analyzing_dependencies", component=component_id)
        
        query = """
        MATCH (s)-[r:REQUIRES|DEPENDS_ON*1..3]->(t)
        WHERE s.id = $component_id OR s.name = $component_id OR s.version = $component_id
        RETURN t.id AS required_component, labels(t)[0] AS type, type(r[-1]) AS relationship
        """
        
        results = await graph_db.execute_read(query, {"component_id": component_id})
        
        dependencies = []
        for row in results:
            dependencies.append({
                "component": row["required_component"],
                "type": row["type"],
                "relationship": row["relationship"]
            })
            
        return {
            "target": component_id,
            "required_chain": dependencies
        }

dependency_analyzer = DependencyAnalyzer()
