import structlog
from typing import Dict, Any, List
from app.agents.compliance_validation import compliance_validation_agent
from app.agents.root_cause_analysis import root_cause_analysis_agent
from app.core.neo4j_client import get_neo4j

logger = structlog.get_logger()

class ValidationService:
    async def validate_device(self, device_state: Dict[str, Any]) -> Dict[str, Any]:
        """Validate device compliance and generate RCA for any violations."""
        logger.info("service_validating_device", device=device_state.get("device_id"))
        
        # 1. Fetch relevant rules from Knowledge Graph based on device model
        neo4j = await get_neo4j()
        query = """
        MATCH (d:Device {name: $model})-[r]-(c:Component)
        RETURN r, c
        LIMIT 50
        """
        # simplified mocked rule fetching for demonstration
        rules_records = await neo4j.execute_read(query, {"model": device_state.get("model", "")})
        rules = [{"rule": str(rec)} for rec in rules_records]
        
        # 2. Validate compliance
        validation_result = await compliance_validation_agent.validate_state(device_state, rules)
        
        # 3. If non-compliant, run RCA
        rca_results = []
        if not validation_result.is_compliant:
            for violation in validation_result.violations:
                rca = await root_cause_analysis_agent.analyze(
                    violation=violation.model_dump(),
                    device_state=device_state,
                    graph_context=str(rules)
                )
                rca_results.append({
                    "violation": violation.model_dump(),
                    "rca": rca.model_dump()
                })
                
        return {
            "validation": validation_result.model_dump(),
            "root_cause_analysis": rca_results
        }

validation_service = ValidationService()
