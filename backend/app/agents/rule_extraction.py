import structlog
from typing import List, Optional
from pydantic import BaseModel, Field
from app.core.openai_client import openai_client

logger = structlog.get_logger()

# Structured Outputs
class CompatibilityRelationship(BaseModel):
    source_component: str = Field(description="The component requiring compatibility (e.g., BIOS 1.20)")
    target_component: str = Field(description="The component being depended on (e.g., iDRAC 7.05)")
    relationship_type: str = Field(description="REQUIRES, CONFLICTS_WITH, SUPPORTED_BY, SUPERSEDES")
    description: str = Field(description="Explanation of the constraint")

class ExtractedRules(BaseModel):
    device_models: List[str] = Field(default_factory=list)
    bios_versions: List[str] = Field(default_factory=list)
    firmware_versions: List[str] = Field(default_factory=list)
    drivers: List[str] = Field(default_factory=list)
    os_versions: List[str] = Field(default_factory=list)
    relationships: List[CompatibilityRelationship] = Field(default_factory=list)
    constraints: List[str] = Field(default_factory=list)
    upgrade_requirements: List[str] = Field(default_factory=list)

class CompatibilityRuleExtractionAgent:
    def __init__(self):
        self.system_prompt = """
        You are a highly skilled Compatibility Rule Extraction Agent.
        Your job is to read technical documentation (Dell release notes, KB articles, PDF text)
        and extract all hardware, software, BIOS, firmware, driver, and OS entities.
        You must accurately identify the relationships between these entities (e.g., dependencies, conflicts).
        """

    async def extract_rules(self, text: str) -> ExtractedRules:
        """Extract compatibility rules from text using OpenAI structured output."""
        logger.info("extracting_rules", text_length=len(text))
        prompt = f"Analyze the following document chunk and extract the entities and relationships:\n\n{text}"
        
        result = await openai_client.generate_structured_output(
            prompt=prompt,
            response_model=ExtractedRules,
            system_prompt=self.system_prompt,
            temperature=0.0
        )
        return result

rule_extraction_agent = CompatibilityRuleExtractionAgent()
