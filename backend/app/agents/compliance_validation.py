import structlog
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from app.core.openai_client import openai_client

logger = structlog.get_logger()

class Violation(BaseModel):
    component: str = Field(description="The component causing the violation")
    expected_state: str = Field(description="The required version or state")
    current_state: str = Field(description="The actual version or state")
    severity: str = Field(description="critical, high, medium, low")
    description: str = Field(description="Details of the violation")

class ComplianceResult(BaseModel):
    is_compliant: bool
    confidence_score: float = Field(ge=0.0, le=1.0)
    violations: List[Violation] = Field(default_factory=list)
    missing_dependencies: List[str] = Field(default_factory=list)

class ComplianceValidationAgent:
    def __init__(self):
        self.system_prompt = """
        You are a Compliance Validation Agent.
        Given a current device state (OS, BIOS, drivers, firmware) and the known compatibility rules,
        determine if the device is compliant. Identify any violations and missing dependencies.
        Return the structured result.
        """

    async def validate_state(self, current_state: Dict[str, Any], rules: List[Dict[str, Any]]) -> ComplianceResult:
        """Validate current state against known rules."""
        logger.info("validating_compliance", device=current_state.get("device_id", "unknown"))
        
        prompt = f"""
        Current Device State:
        {current_state}

        Known Rules & Constraints:
        {rules}

        Assess the compliance of this device based strictly on these rules.
        """
        
        result = await openai_client.generate_structured_output(
            prompt=prompt,
            response_model=ComplianceResult,
            system_prompt=self.system_prompt
        )
        return result

compliance_validation_agent = ComplianceValidationAgent()
