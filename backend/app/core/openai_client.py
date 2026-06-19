import os
import json
import structlog
from typing import Any, Dict, List, Optional, Type
from pydantic import BaseModel
import openai
from openai import AsyncOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

logger = structlog.get_logger()

class OpenAIClient:
    def __init__(self):
        self.api_key = os.environ.get("OPENAI_API_KEY", "dummy-key-for-now")
        self.client = AsyncOpenAI(api_key=self.api_key)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def generate_structured_output(
        self,
        prompt: str,
        response_model: Type[BaseModel],
        system_prompt: str = "You are a helpful AI assistant.",
        model: str = "gpt-4o",
        temperature: float = 0.0
    ) -> BaseModel:
        """Generate structured output using OpenAI JSON mode and Pydantic."""
        try:
            response = await self.client.beta.chat.completions.parse(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                response_format=response_model,
                temperature=temperature
            )
            return response.choices[0].message.parsed
        except Exception as e:
            logger.error("openai_structured_output_error", error=str(e))
            raise

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def generate_text(
        self,
        prompt: str,
        system_prompt: str = "You are a helpful AI assistant.",
        model: str = "gpt-4o",
        temperature: float = 0.7
    ) -> str:
        """Generate standard text response."""
        try:
            response = await self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error("openai_text_output_error", error=str(e))
            raise

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=5))
    async def generate_embedding(self, text: str, model: str = "text-embedding-3-small") -> List[float]:
        """Generate vector embedding for text."""
        try:
            response = await self.client.embeddings.create(
                input=text,
                model=model
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error("openai_embedding_error", error=str(e))
            raise

openai_client = OpenAIClient()
