"""
NAI (Nutanix AI) Integration Module
Handles communication with Nutanix AI inference endpoints
Owner: @alfaz
"""

import os
import logging
from typing import Dict, Any, Optional
import httpx
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)


class NAIClient:
    """Client for interacting with Nutanix AI (NAI) API"""
    
    def __init__(self):
        """Initialize NAI client with API credentials"""
        self.api_key = os.getenv("NAI_API_KEY")
        self.base_url = os.getenv("NAI_BASE_URL", "https://nai-dre.beta.p10y.ntnxdpro.com/api/v1")
        self.model = os.getenv("NAI_MODEL", "llama-70b-4b-objects")
        
        if not self.api_key:
            logger.warning("NAI_API_KEY not found in environment variables")
        
        # Initialize client with SSL verification disabled
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "accept": "application/json"
            },
            timeout=30.0,
            verify=False  # Skip SSL verification as per curl command (-k flag)
        )
        
        logger.info(f"NAI client initialized with model: {self.model}")
    
    async def get_inference(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None,
        temperature: float = 0.7,
        max_tokens: int = 256,
        stream: bool = False
    ) -> Dict[str, Any]:
        """
        Get inference from NAI model
        
        Args:
            prompt: User's input prompt
            context: Additional context for the prompt
            temperature: Model temperature (0.0 to 1.0)
            max_tokens: Maximum tokens in response
            stream: Whether to stream the response
            
        Returns:
            Dictionary containing model response
        """
        try:
            # Build system message with context
            system_message = self._build_system_message(context)
            
            # Prepare messages array
            messages = [
                {"role": "system", "content": system_message},
                {"role": "user", "content": prompt}
            ]
            
            # Prepare request payload
            payload = {
                "model": self.model,
                "messages": messages,
                "max_tokens": max_tokens,
                "stream": stream
            }
            
            # Add temperature if provided
            if temperature is not None:
                payload["temperature"] = temperature
            
            logger.info(f"Sending inference request to NAI for prompt: {prompt[:50]}...")
            
            # Make API call
            response = await self.client.post("/chat/completions", json=payload)
            response.raise_for_status()
            
            result = response.json()
            
            # Extract text from response
            text = result["choices"][0]["message"]["content"]
            
            logger.info("Successfully received inference response from NAI")
            
            return {
                "text": text,
                "model": self.model,
                "usage": result.get("usage", {}),
                "finish_reason": result["choices"][0].get("finish_reason")
            }
            
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error from NAI: {e.response.status_code} - {e.response.text}")
            raise Exception(f"NAI API error: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Error getting inference from NAI: {str(e)}")
            raise
    
    def _build_system_message(self, context: Optional[Dict[str, Any]] = None) -> str:
        """
        Build system message with context for the model
        
        Args:
            context: Additional context information
            
        Returns:
            Formatted system message
        """
        base_message = """You are an intelligent assistant for the DRIVA application powered by Nutanix AI. 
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
        logger.info("NAI client closed")


# Example usage and testing
async def test_nai():
    """Test function for NAI integration"""
    client = NAIClient()
    
    try:
        response = await client.get_inference(
            prompt="Explain Deep Neural Networks in simple terms",
            context={"application": "DRIVA", "task": "educational"}
        )
        print("Response:", response)
        print("\nGenerated Text:")
        print(response["text"])
    finally:
        await client.close()


if __name__ == "__main__":
    import asyncio
    asyncio.run(test_nai())

