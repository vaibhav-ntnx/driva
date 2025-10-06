"""
Main FastAPI Application for DRIVA Chatbot
This application handles chat prompts, processes them using AI models,
and executes appropriate endpoints based on the model's output.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import logging
from contextlib import asynccontextmanager

from together_ai_integration import TogetherAIClient
from v4_endpoints_integration import V4EndpointsHandler
from llama_agent import LLaMAAgent
from mcp_server import MCPServer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize components
together_ai_client = None
v4_handler = None
llama_agent = None
mcp_server = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events"""
    global together_ai_client, v4_handler, llama_agent, mcp_server
    
    # Startup
    logger.info("Initializing DRIVA Chatbot API...")
    
    try:
        # Initialize Together AI client
        together_ai_client = TogetherAIClient()
        logger.info("Together AI client initialized")
        
        # Initialize V4 endpoints handler
        v4_handler = V4EndpointsHandler()
        logger.info("V4 endpoints handler initialized")
        
        # Initialize LLaMA Agent
        llama_agent = LLaMAAgent()
        logger.info("LLaMA Agent initialized")
        
        # Initialize MCP Server
        mcp_server = MCPServer()
        logger.info("MCP Server initialized")
        
        logger.info("All components initialized successfully")
    except Exception as e:
        logger.error(f"Error during startup: {str(e)}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down DRIVA Chatbot API...")
    # Add any cleanup logic here


# Initialize FastAPI app with lifespan
app = FastAPI(
    title="DRIVA Chatbot API",
    description="AI-powered chatbot with agentic capabilities",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this based on your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    """Request model for chat endpoint"""
    prompt: str
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None


class ChatResponse(BaseModel):
    """Response model for chat endpoint"""
    response: str
    action_type: str  # 'read' or 'write'
    executed_endpoint: Optional[str] = None
    data: Optional[Dict[str, Any]] = None
    success: bool
    message: Optional[str] = None


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "DRIVA Chatbot API is running",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Detailed health check endpoint"""
    return {
        "status": "healthy",
        "components": {
            "together_ai": together_ai_client is not None,
            "v4_handler": v4_handler is not None,
            "llama_agent": llama_agent is not None,
            "mcp_server": mcp_server is not None
        }
    }


@app.post("/api/chat", response_model=ChatResponse)
async def process_chat(request: ChatRequest):
    """
    Main chat endpoint that processes user prompts
    
    Flow:
    1. Receive user prompt
    2. Send to Together AI inference endpoint
    3. Determine action type (read/write)
    4. Execute appropriate V4 endpoint
    5. Return response with data
    """
    try:
        logger.info(f"Processing chat request: {request.prompt[:50]}...")
        
        # Step 1: Get model instructions from Together AI
        model_response = await together_ai_client.get_inference(
            prompt=request.prompt,
            context=request.context
        )
        
        # Step 2: Use LLaMA Agent to determine action
        agent_decision = await llama_agent.analyze_intent(
            user_prompt=request.prompt,
            model_response=model_response
        )
        
        # Step 3: Execute appropriate endpoint based on action type
        if agent_decision["action_type"] == "read":
            # Execute GET endpoint
            result = await v4_handler.execute_read_action(
                endpoint=agent_decision["endpoint"],
                parameters=agent_decision["parameters"]
            )
        elif agent_decision["action_type"] == "write":
            # Execute POST endpoint
            result = await v4_handler.execute_write_action(
                endpoint=agent_decision["endpoint"],
                data=agent_decision["data"]
            )
        else:
            # No action needed, just return response
            result = {"data": None}
        
        # Step 4: Format and return response
        return ChatResponse(
            response=model_response.get("text", ""),
            action_type=agent_decision["action_type"],
            executed_endpoint=agent_decision.get("endpoint"),
            data=result.get("data"),
            success=True,
            message="Request processed successfully"
        )
        
    except Exception as e:
        logger.error(f"Error processing chat request: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/chat/stream")
async def process_chat_stream(request: ChatRequest):
    """
    Streaming chat endpoint for real-time responses
    TODO: Implement Server-Sent Events (SSE) for streaming
    """
    raise HTTPException(status_code=501, detail="Streaming not yet implemented")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

