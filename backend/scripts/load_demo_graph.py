import asyncio
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.graph.neo4j_client import graph_db
from app.graph.graph_builder import graph_builder

# Simulated Extracted Rules for the Knowledge Graph
demo_rules = {
    "device_models": ["Latitude 7440", "Latitude 5540", "OptiPlex 7010", "Precision 5680", "PowerEdge R760"],
    "bios_versions": ["1.18.0", "1.20.0", "1.12.0", "1.16.0", "2.8.0", "2.10.0"],
    "firmware_versions": ["16.20.0", "16.50.0", "6.50.00", "7.05.00"],
    "drivers": ["Iris Xe 31.0", "NVIDIA RTX A1000 546.33", "NVIDIA RTX A1000 551.86", "Thunderbolt 1.42", "Thunderbolt 1.50"],
    "os_versions": ["Windows 11 23H2", "Windows 11 24H2", "Windows 10 22H2", "RHEL 9.3"],
    "relationships": [
        {"source_component": "Latitude 7440", "target_component": "1.20.0", "relationship_type": "COMPATIBLE_WITH", "description": ""},
        {"source_component": "Latitude 7440", "target_component": "Windows 11 24H2", "relationship_type": "COMPATIBLE_WITH", "description": ""},
        {"source_component": "1.20.0", "target_component": "16.50.0", "relationship_type": "DEPENDS_ON", "description": "BIOS 1.20.0 requires Intel ME 16.50.0+"},
        {"source_component": "1.18.0", "target_component": "Windows 11 24H2", "relationship_type": "CONFLICTS_WITH", "description": "TPM Attestation Failure"},
        {"source_component": "PowerEdge R760", "target_component": "2.10.0", "relationship_type": "COMPATIBLE_WITH", "description": ""},
        {"source_component": "2.10.0", "target_component": "7.05.00", "relationship_type": "DEPENDS_ON", "description": "BIOS 2.10 requires iDRAC 7.05+"},
        {"source_component": "2.10.0", "target_component": "6.50.00", "relationship_type": "CONFLICTS_WITH", "description": "Thermal control issues"},
        {"source_component": "Windows 11 24H2", "target_component": "Iris Xe 31.0", "relationship_type": "REQUIRES", "description": ""},
        {"source_component": "1.20.0", "target_component": "1.18.0", "relationship_type": "SUPERSEDES", "description": ""}
    ]
}

async def load_graph():
    print("Connecting to Neo4j...")
    await graph_db.connect()
    
    print("Clearing existing graph...")
    await graph_db.execute_write("MATCH (n) DETACH DELETE n")
    
    print("Building demo graph...")
    await graph_builder.build_from_rules(demo_rules)
    
    print("Demo graph loaded successfully!")
    await graph_db.close()

if __name__ == "__main__":
    asyncio.run(load_graph())
