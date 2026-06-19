import structlog
from typing import List, Dict, Any
from app.graph.neo4j_client import graph_db
from app.graph.models import PathResult

logger = structlog.get_logger()

class PathAnalyzer:
    async def find_path(self, start_node: str, end_node: str) -> PathResult:
        """Find the dependency/compatibility path between two nodes."""
        logger.info("finding_graph_path", start=start_node, end=end_node)
        
        query = """
        MATCH p = shortestPath((s)-[*..5]-(t))
        WHERE (s.id = $start OR s.name = $start OR s.version = $start)
          AND (t.id = $end OR t.name = $end OR t.version = $end)
        RETURN [n IN nodes(p) | {id: n.id, type: labels(n)[0]}] AS path_nodes,
               [r IN relationships(p) | type(r)] AS path_rels
        """
        
        results = await graph_db.execute_read(query, {"start": start_node, "end": end_node})
        
        if not results:
            return PathResult(start_node=start_node, end_node=end_node, path=[])
            
        record = results[0]
        nodes = record.get("path_nodes", [])
        rels = record.get("path_rels", [])
        
        constructed_path = []
        for i in range(len(nodes)):
            constructed_path.append(nodes[i])
            if i < len(rels):
                constructed_path.append({"relationship": rels[i]})
                
        return PathResult(
            start_node=start_node,
            end_node=end_node,
            path=constructed_path
        )

path_analyzer = PathAnalyzer()
