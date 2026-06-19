import structlog
from typing import Dict, Any
from app.agents.rule_extraction import rule_extraction_agent
from app.core.neo4j_client import get_neo4j

logger = structlog.get_logger()

class ExtractionService:
    async def extract_and_store_rules(self, text: str, source_doc_id: str) -> Dict[str, Any]:
        """Extract rules using OpenAI and store the resulting graph into Neo4j."""
        logger.info("service_extracting_rules", doc_id=source_doc_id)
        
        # Extract rules
        extracted = await rule_extraction_agent.extract_rules(text)
        
        # Store in Neo4j
        neo4j = await get_neo4j()
        
        # Create Device nodes
        for dev in extracted.device_models:
            await neo4j.execute_write("MERGE (d:Device {name: $name})", {"name": dev})
            
        # Create Component nodes
        for bios in extracted.bios_versions:
            await neo4j.execute_write("MERGE (b:BIOS {version: $v})", {"v": bios})
            
        for fw in extracted.firmware_versions:
            await neo4j.execute_write("MERGE (f:Firmware {version: $v})", {"v": fw})
            
        for os_ver in extracted.os_versions:
            await neo4j.execute_write("MERGE (o:OS {version: $v})", {"v": os_ver})
            
        for driver in extracted.drivers:
            await neo4j.execute_write("MERGE (d:Driver {name: $v})", {"v": driver})
            
        # Create Relationships
        for rel in extracted.relationships:
            # We assume a generic merge for demonstration, mapping string names to nodes
            query = f"""
            MERGE (s:Component {{name: $source}})
            MERGE (t:Component {{name: $target}})
            MERGE (s)-[r:{rel.relationship_type}]->(t)
            SET r.description = $desc
            """
            await neo4j.execute_write(query, {
                "source": rel.source_component,
                "target": rel.target_component,
                "desc": rel.description
            })
            
        return extracted.model_dump()

extraction_service = ExtractionService()
