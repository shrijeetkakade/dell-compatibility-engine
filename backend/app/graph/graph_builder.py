import structlog
from typing import List, Dict, Any
from app.graph.neo4j_client import graph_db

logger = structlog.get_logger()

class GraphBuilder:
    async def build_from_rules(self, extracted_rules: Dict[str, Any]):
        """Transform extracted compatibility rules into Neo4j nodes and edges."""
        logger.info("building_graph_from_rules")
        
        # Merge Devices
        for device in extracted_rules.get("device_models", []):
            await graph_db.execute_write(
                "MERGE (n:Device {name: $name, id: $name})",
                {"name": device}
            )

        # Merge Components
        for bios in extracted_rules.get("bios_versions", []):
            await graph_db.execute_write(
                "MERGE (n:BIOS {version: $version, id: $version})",
                {"version": bios}
            )
            
        for fw in extracted_rules.get("firmware_versions", []):
            await graph_db.execute_write(
                "MERGE (n:Firmware {version: $version, id: $version})",
                {"version": fw}
            )
            
        for driver in extracted_rules.get("drivers", []):
            await graph_db.execute_write(
                "MERGE (n:Driver {name: $name, id: $name})",
                {"name": driver}
            )
            
        for os_ver in extracted_rules.get("os_versions", []):
            await graph_db.execute_write(
                "MERGE (n:OperatingSystem {version: $version, id: $version})",
                {"version": os_ver}
            )

        # Merge Relationships
        for rel in extracted_rules.get("relationships", []):
            query = f"""
            MATCH (s) WHERE s.id = $source OR s.name = $source OR s.version = $source
            MATCH (t) WHERE t.id = $target OR t.name = $target OR t.version = $target
            MERGE (s)-[r:{rel['relationship_type']}]->(t)
            SET r.description = $desc
            """
            await graph_db.execute_write(query, {
                "source": rel["source_component"],
                "target": rel["target_component"],
                "desc": rel.get("description", "")
            })

graph_builder = GraphBuilder()
