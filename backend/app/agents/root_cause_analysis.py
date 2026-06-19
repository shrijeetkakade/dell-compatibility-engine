import structlog
from typing import List, Dict, Any
from pydantic import BaseModel, Field
from app.core.openai_client import openai_client

logger = structlog.get_logger()

class RootCauseResult(BaseModel):
    why_occurred: str = Field(description="Detailed explanation of why the violation occurred")
    dependency_chain: List[str] = Field(description="Step-by-step dependency chain leading to the issue")
    business_impact: str = Field(description="Impact of this violation on business/device functionality")
    risk_score: float = Field(ge=0.0, le=1.0, description="Calculated risk score")
    confidence_score: float = Field(ge=0.0, le=1.0, description="Confidence in this assessment")

class RootCauseAnalysisAgent:
    def __init__(self):
        self.system_prompt = """
        You are a Root Cause Analysis Agent.
        Given a specific compliance violation, the device state, and the graph of dependencies,
        explain exactly why the violation occurred, the full dependency chain involved,
        the potential business impact, and assess the risk score.
        """

    async def analyze(self, violation: Dict[str, Any], device_state: Dict[str, Any], graph_context: str = "") -> RootCauseResult:
        """Perform root cause analysis on a specific violation."""
        logger.info("running_rca", violation=violation.get("component"))
        
        # Optionally use path analyzer dynamically if graph_context is empty
        if not graph_context:
            from app.graph.path_analyzer import path_analyzer
            path_res = await path_analyzer.find_path(device_state.get("device_id", ""), violation.get("component", ""))
            graph_context = str(path_res.model_dump())

        prompt = f"""
        Violation Details:
        {violation}

        Device State:
        {device_state}

        Graph / Knowledge Context (Dependency Paths):
        {graph_context}

        Provide a detailed root cause analysis.
        """
        
        result = await openai_client.generate_structured_output(
            prompt=prompt,
            response_model=RootCauseResult,
            system_prompt=self.system_prompt
        )
        return result

root_cause_analysis_agent = RootCauseAnalysisAgent()
