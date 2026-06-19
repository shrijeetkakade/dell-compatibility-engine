import structlog
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from app.core.openai_client import openai_client

logger = structlog.get_logger()

class RemediationStep(BaseModel):
    step_number: int
    action: str = Field(description="Description of the action to take")
    command: Optional[str] = Field(description="Command-line snippet if applicable (e.g. dell-cmd-update)")
    risk_level: str = Field(description="low, medium, high")

class RemediationPlan(BaseModel):
    upgrade_path: List[RemediationStep] = Field(default_factory=list)
    rollback_path: List[RemediationStep] = Field(default_factory=list)
    patch_recommendations: List[str] = Field(default_factory=list)
    deployment_recommendations: str = Field(description="Strategic deployment advice (e.g. rings, canary)")
    risk_mitigation_plan: str = Field(description="Steps to mitigate the identified risks")
    estimated_effort_minutes: int

class RemediationAgent:
    def __init__(self):
        self.system_prompt = """
        You are a Remediation Agent.
        Given a current non-compliant device state, root cause analysis, and required target state,
        generate a step-by-step remediation plan to bring the device into compliance safely.
        Provide exact commands where applicable and formulate a safe rollback path.
        """

    async def generate_plan(self, current_state: Dict[str, Any], target_state: Dict[str, Any], rca_context: str = "") -> RemediationPlan:
        """Generate a remediation and rollback plan."""
        logger.info("generating_remediation", device=current_state.get("device_id"))
        
        # Use dependency analyzer if context is missing
        if not rca_context:
            from app.graph.dependency_analyzer import dependency_analyzer
            deps = await dependency_analyzer.analyze_dependencies(target_state.get("target_id", ""))
            rca_context = str(deps)

        prompt = f"""
        Current State:
        {current_state}

        Target Expected State / Rule Requirements:
        {target_state}

        Root Cause Analysis & Graph Dependency Context:
        {rca_context}

        Formulate a comprehensive remediation and rollback plan.
        """
        
        result = await openai_client.generate_structured_output(
            prompt=prompt,
            response_model=RemediationPlan,
            system_prompt=self.system_prompt
        )
        return result

remediation_agent = RemediationAgent()
