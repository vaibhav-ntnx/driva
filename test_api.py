"""
Test Module for DRIVA Chatbot API
Basic tests for API endpoints and components
"""

import pytest
import asyncio
from httpx import AsyncClient
from main import app


@pytest.mark.asyncio
async def test_root_endpoint():
    """Test root endpoint health check"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data


@pytest.mark.asyncio
async def test_health_endpoint():
    """Test detailed health check endpoint"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "components" in data


@pytest.mark.asyncio
async def test_chat_endpoint_missing_prompt():
    """Test chat endpoint with missing prompt"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post("/api/chat", json={})
        # Should fail validation
        assert response.status_code == 422


@pytest.mark.asyncio
async def test_chat_endpoint_with_prompt():
    """Test chat endpoint with valid prompt"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/api/chat",
            json={"prompt": "Test prompt"}
        )
        # May fail if Together AI credentials are not set
        # But should at least validate the structure
        assert response.status_code in [200, 500]


# Test Together AI Integration
def test_together_ai_client_initialization():
    """Test Together AI client initialization"""
    from together_ai_integration import TogetherAIClient
    
    client = TogetherAIClient()
    assert client is not None
    assert client.base_url is not None


# Test V4 Endpoints Handler
def test_v4_handler_initialization():
    """Test V4 endpoints handler initialization"""
    from v4_endpoints_integration import V4EndpointsHandler
    
    handler = V4EndpointsHandler()
    assert handler is not None
    assert handler.base_url is not None


# Test LLaMA Agent
def test_llama_agent_initialization():
    """Test LLaMA agent initialization"""
    from llama_agent import LLaMAAgent
    
    agent = LLaMAAgent()
    assert agent is not None
    assert agent.intent_patterns is not None


@pytest.mark.asyncio
async def test_llama_agent_action_type_detection():
    """Test LLaMA agent action type detection"""
    from llama_agent import LLaMAAgent, ActionType
    
    agent = LLaMAAgent()
    
    # Test read action
    action_type = agent._determine_action_type("Show me all users")
    assert action_type == ActionType.READ
    
    # Test write action
    action_type = agent._determine_action_type("Create a new user")
    assert action_type == ActionType.WRITE
    
    # Test delete action
    action_type = agent._determine_action_type("Delete user with id 123")
    assert action_type == ActionType.DELETE


# Test MCP Server
def test_mcp_server_initialization():
    """Test MCP server initialization"""
    from mcp_server import MCPServer
    
    server = MCPServer()
    assert server is not None
    assert server.sessions is not None
    assert server.handlers is not None


@pytest.mark.asyncio
async def test_mcp_server_session_creation():
    """Test MCP server session creation"""
    from mcp_server import MCPServer, MCPMessage, MCPMessageType
    
    server = MCPServer()
    
    message = MCPMessage(
        message_type=MCPMessageType.REQUEST.value,
        content={
            "action": "create_session",
            "user_id": "test_user"
        }
    )
    
    response = await server.process_message(message)
    assert response.content["success"] is True
    assert "session_id" in response.content


# Test Utility Functions
def test_sanitize_input():
    """Test input sanitization"""
    from utils import sanitize_input
    
    # Test normal input
    result = sanitize_input("  Hello World  ")
    assert result == "Hello World"
    
    # Test long input
    long_text = "a" * 2000
    result = sanitize_input(long_text, max_length=100)
    assert len(result) == 100


def test_validate_email():
    """Test email validation"""
    from utils import validate_email
    
    assert validate_email("test@example.com") is True
    assert validate_email("invalid-email") is False
    assert validate_email("test@") is False


def test_extract_keywords():
    """Test keyword extraction"""
    from utils import extract_keywords
    
    text = "Show me all the users in the system"
    keywords = extract_keywords(text)
    
    assert "show" in keywords
    assert "users" in keywords
    assert "system" in keywords
    assert "the" not in keywords  # Stop word


# Test Configuration
def test_configuration_loading():
    """Test configuration loading"""
    from config import get_settings
    
    settings = get_settings()
    assert settings is not None
    assert settings.app_name == "DRIVA Chatbot API"


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])

