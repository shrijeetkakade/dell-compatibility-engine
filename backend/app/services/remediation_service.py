import structlog
from typing import Dict, Any
from app.agents.remediation import remediation_agent

logger = structlog.get_logger()

class RemediationService:
    async def generate_remediation_plan(self, current_state: Dict[str, Any], target_state: Dict[str, Any], rca_context: str) -> Dict[str, Any]:
        """Generate full remediation and rollback plans."""
        logger.info("service_generating_remediation", device=current_state.get("device_id"))
        
        plan = await remediation_agent.generate_plan(
            current_state=current_state,
            target_state=target_state,
            rca_context=rca_context
        )
        
        return plan.model_dump()

remediation_service = RemediationService()
