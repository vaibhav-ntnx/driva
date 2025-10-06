"""
Together AI Integration Module
Handles communication with Together AI inference endpoints
Owner: @alfaz
"""

import os
import logging
from typing import Dict, Any, Optional
import httpx
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)


class TogetherAIClient:
    """Client for interacting with Together AI API"""
    
    def __init__(self):
        """Initialize Together AI client with API credentials"""
        self.api_key = os.getenv("TOGETHER_AI_API_KEY")
        self.base_url = os.getenv("TOGETHER_AI_BASE_URL", "https://api.together.xyz/v1")
        self.model = os.getenv("TOGETHER_AI_MODEL", "meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo")
        
        if not self.api_key:
            logger.warning("TOGETHER_AI_API_KEY not found in environment variables")
        
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            },
            timeout=30.0
        )
        
        logger.info(f"Together AI client initialized with model: {self.model}")
    
    async def get_inference(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None,
        temperature: float = 0.7,
        max_tokens: int = 512
    ) -> Dict[str, Any]:
        """
        Get inference from Together AI model
        
        Args:
            prompt: User's input prompt
            context: Additional context for the prompt
            temperature: Model temperature (0.0 to 1.0)
            max_tokens: Maximum tokens in response
            
        Returns:
            Dictionary containing model response
        """
        try:
            # Build system message with context
            system_message = self._build_system_message(context)
            
            # Prepare request payload
            payload = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": prompt}
                ],
                "temperature": temperature,
                "max_tokens": max_tokens,
                "top_p": 0.9,
                "top_k": 50,
                "repetition_penalty": 1.0
            }
            
            logger.info(f"Sending inference request to Together AI for prompt: {prompt[:50]}...")
            
            # Make API call
            response = await self.client.post("/chat/completions", json=payload)
            response.raise_for_status()
            
            result = response.json()
            
            # Extract text from response
            text = result["choices"][0]["message"]["content"]
            
            logger.info("Successfully received inference response")
            
            return {
                "text": text,
                "model": self.model,
                "usage": result.get("usage", {}),
                "finish_reason": result["choices"][0].get("finish_reason")
            }
            
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error from Together AI: {e.response.status_code} - {e.response.text}")
            raise Exception(f"Together AI API error: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Error getting inference from Together AI: {str(e)}")
            raise
    
    def _build_system_message(self, context: Optional[Dict[str, Any]] = None) -> str:
        """
        Build system message with context for the model
        
        Args:
            context: Additional context information
            
        Returns:
            Formatted system message
        """
        base_message = """You are an intelligent assistant for the DRIVA application. 
Your role is to understand user requests and provide clear, actionable instructions.

When analyzing user prompts, determine:
1. The intent (query data, modify data, general question)
2. The specific action needed
3. Any parameters or data required

Respond in a structured format that can be easily parsed."""
        
        if context:
            base_message += f"\n\nAdditional Context:\n{context}"
        
        return base_message
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()
        logger.info("Together AI client closed")


# Example usage and testing
async def test_together_ai():
    """Test function for Together AI integration"""
    client = TogetherAIClient()
    
    try:
        response = await client.get_inference(
            prompt="What is the weather like today?",
            context={"user_location": "San Francisco"}
        )
        print("Response:", response)
    finally:
        await client.close()


if __name__ == "__main__":
    import asyncio
    asyncio.run(test_together_ai())

