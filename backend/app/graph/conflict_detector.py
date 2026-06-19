import structlog
from typing import List, Dict, Any
from app.graph.neo4j_client import graph_db
from app.graph.models import ConflictResult

logger = structlog.get_logger()

class ConflictDetector:
    async def detect_conflicts(self, target_state: Dict[str, Any]) -> List[ConflictResult]:
        """Detect conflicts within a specific configuration state."""
        logger.info("detecting_graph_conflicts")
        conflicts = []
        
        # We query the graph for explicit CONFLICTS_WITH relationships between any components in the state
        components = list(target_state.values())
        
        query = """
        MATCH (s)-[r:CONFLICTS_WITH]-(t)
        WHERE (s.id IN $components OR s.name IN $components OR s.version IN $components)
          AND (t.id IN $components OR t.name IN $components OR t.version IN $components)
        RETURN s.id AS source, t.id AS target, r.description AS desc
        """
        results = await graph_db.execute_read(query, {"components": components})
        
        # Deduplicate bidirectional matches
        seen = set()
        for res in results:
            pair = tuple(sorted([res["source"], res["target"]]))
            if pair not in seen:
                seen.add(pair)
                conflicts.append(
                    ConflictResult(
                        severity="critical",
                        risk_score=0.9,
                        affected_components=list(pair),
                        description=res.get("desc", "Known incompatibility detected in knowledge graph.")
                    )
                )
                
        return conflicts

conflict_detector = ConflictDetector()
