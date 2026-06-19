import structlog
from typing import List, Dict, Any
from pydantic import BaseModel, Field
from app.core.openai_client import openai_client

logger = structlog.get_logger()

class Conflict(BaseModel):
    component: str
    issue: str
    severity: str

class SimulationResult(BaseModel):
    compatibility_risks: List[str] = Field(description="Identified risks of the upgrade")
    dependency_conflicts: List[Conflict] = Field(description="Specific component conflicts expected")
    upgrade_steps_required: List[str] = Field(description="Mandatory steps needed for a successful upgrade")
    impact_assessment: str = Field(description="Overall blast radius and business impact summary")
    success_probability: float = Field(ge=0.0, le=1.0)

class UpgradeSimulationAgent:
    def __init__(self):
        self.system_prompt = """
        You are an Upgrade Simulation Agent.
        Given a batch of current device states and a target configuration state (e.g. Windows 11 24H2),
        predict what will break, identify compatibility risks, and assess the impact.
        """

    async def simulate(self, current_state: Dict[str, Any], target_state: Dict[str, Any], knowledge_graph: str = "") -> SimulationResult:
        """Simulate an upgrade scenario."""
        logger.info("running_simulation", target=target_state)
        
        # Use conflict detector if graph context is missing
        if not knowledge_graph:
            from app.graph.conflict_detector import conflict_detector
            conflicts = await conflict_detector.detect_conflicts(target_state)
            knowledge_graph = str([c.model_dump() for c in conflicts])

        prompt = f"""
        Current Environment Snapshot:
        {current_state}

        Proposed Target State:
        {target_state}

        Graph Conflicts & Impact Context:
        {knowledge_graph}

        Simulate the upgrade process and predict the impact.
        """
        
        result = await openai_client.generate_structured_output(
            prompt=prompt,
            response_model=SimulationResult,
            system_prompt=self.system_prompt
        )
        return result

upgrade_simulation_agent = UpgradeSimulationAgent()
