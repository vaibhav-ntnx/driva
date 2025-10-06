"""
Frontend Integration Module
WebSocket and SSE endpoints for real-time chatbot integration
Owner: @md.shahnawaz
"""

import logging
import json
from typing import Dict, Any, Optional
from fastapi import WebSocket, WebSocketDisconnect
from datetime import datetime

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages WebSocket connections for real-time chat"""
    
    def __init__(self):
        """Initialize connection manager"""
        self.active_connections: Dict[str, WebSocket] = {}
        logger.info("Connection manager initialized")
    
    async def connect(self, websocket: WebSocket, client_id: str):
        """
        Accept and store WebSocket connection
        
        Args:
            websocket: WebSocket connection
            client_id: Unique client identifier
        """
        await websocket.accept()
        self.active_connections[client_id] = websocket
        logger.info(f"Client connected: {client_id}")
    
    def disconnect(self, client_id: str):
        """
        Remove WebSocket connection
        
        Args:
            client_id: Client identifier
        """
        if client_id in self.active_connections:
            del self.active_connections[client_id]
            logger.info(f"Client disconnected: {client_id}")
    
    async def send_personal_message(self, message: str, client_id: str):
        """
        Send message to specific client
        
        Args:
            message: Message to send
            client_id: Client identifier
        """
        if client_id in self.active_connections:
            websocket = self.active_connections[client_id]
            await websocket.send_text(message)
    
    async def send_json(self, data: Dict[str, Any], client_id: str):
        """
        Send JSON data to specific client
        
        Args:
            data: Data to send
            client_id: Client identifier
        """
        if client_id in self.active_connections:
            websocket = self.active_connections[client_id]
            await websocket.send_json(data)
    
    async def broadcast(self, message: str):
        """
        Broadcast message to all connected clients
        
        Args:
            message: Message to broadcast
        """
        for client_id, websocket in self.active_connections.items():
            try:
                await websocket.send_text(message)
            except Exception as e:
                logger.error(f"Error broadcasting to {client_id}: {str(e)}")
    
    def get_connection_count(self) -> int:
        """Get number of active connections"""
        return len(self.active_connections)


# Global connection manager instance
manager = ConnectionManager()


async def handle_websocket_message(
    websocket: WebSocket,
    client_id: str,
    message: str
) -> Dict[str, Any]:
    """
    Handle incoming WebSocket message
    
    Args:
        websocket: WebSocket connection
        client_id: Client identifier
        message: Incoming message
        
    Returns:
        Response dictionary
    """
    try:
        # Parse message
        data = json.loads(message)
        
        # Extract prompt
        prompt = data.get("prompt", "")
        
        if not prompt:
            return {
                "error": "No prompt provided",
                "timestamp": datetime.now().isoformat()
            }
        
        # TODO: Integrate with main chat processing logic
        # This would call the same logic as /api/chat endpoint
        
        response = {
            "type": "chat_response",
            "response": f"Echo: {prompt}",
            "timestamp": datetime.now().isoformat(),
            "client_id": client_id
        }
        
        return response
        
    except json.JSONDecodeError:
        return {
            "error": "Invalid JSON",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error handling WebSocket message: {str(e)}")
        return {
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }


# Example WebSocket endpoint implementation
"""
Add this to main.py:

from frontend_integration import manager, handle_websocket_message

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await manager.connect(websocket, client_id)
    try:
        while True:
            # Receive message
            message = await websocket.receive_text()
            
            # Process message
            response = await handle_websocket_message(websocket, client_id, message)
            
            # Send response
            await manager.send_json(response, client_id)
    except WebSocketDisconnect:
        manager.disconnect(client_id)
        logger.info(f"Client {client_id} disconnected")
"""


# Frontend JavaScript/TypeScript Integration Example
FRONTEND_EXAMPLE = """
// Example frontend integration code

// WebSocket Connection
class DRIVAChatClient {
  constructor(baseUrl = 'ws://localhost:8000') {
    this.baseUrl = baseUrl;
    this.clientId = this.generateClientId();
    this.ws = null;
    this.handlers = {
      onMessage: null,
      onError: null,
      onConnect: null,
      onDisconnect: null
    };
  }

  generateClientId() {
    return 'client_' + Math.random().toString(36).substr(2, 9);
  }

  connect() {
    this.ws = new WebSocket(`${this.baseUrl}/ws/${this.clientId}`);
    
    this.ws.onopen = () => {
      console.log('Connected to DRIVA chatbot');
      if (this.handlers.onConnect) {
        this.handlers.onConnect();
      }
    };
    
    this.ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      console.log('Received:', data);
      if (this.handlers.onMessage) {
        this.handlers.onMessage(data);
      }
    };
    
    this.ws.onerror = (error) => {
      console.error('WebSocket error:', error);
      if (this.handlers.onError) {
        this.handlers.onError(error);
      }
    };
    
    this.ws.onclose = () => {
      console.log('Disconnected from DRIVA chatbot');
      if (this.handlers.onDisconnect) {
        this.handlers.onDisconnect();
      }
    };
  }

  sendMessage(prompt, context = {}) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      const message = {
        prompt: prompt,
        context: context,
        timestamp: new Date().toISOString()
      };
      this.ws.send(JSON.stringify(message));
    } else {
      console.error('WebSocket is not connected');
    }
  }

  on(event, handler) {
    if (event in this.handlers) {
      this.handlers[event] = handler;
    }
  }

  disconnect() {
    if (this.ws) {
      this.ws.close();
    }
  }
}

// REST API Integration
class DRIVAChatAPI {
  constructor(baseUrl = 'http://localhost:8000') {
    this.baseUrl = baseUrl;
  }

  async sendMessage(prompt, userId = null, sessionId = null, context = {}) {
    try {
      const response = await fetch(`${this.baseUrl}/api/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          prompt: prompt,
          user_id: userId,
          session_id: sessionId,
          context: context
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Error sending message:', error);
      throw error;
    }
  }

  async healthCheck() {
    try {
      const response = await fetch(`${this.baseUrl}/health`);
      return await response.json();
    } catch (error) {
      console.error('Health check failed:', error);
      throw error;
    }
  }
}

// Usage Example
const chatClient = new DRIVAChatClient('ws://localhost:8000');
const chatAPI = new DRIVAChatAPI('http://localhost:8000');

// WebSocket usage
chatClient.on('onConnect', () => {
  console.log('Ready to chat!');
});

chatClient.on('onMessage', (data) => {
  console.log('Bot response:', data.response);
  // Update UI with response
});

chatClient.connect();
chatClient.sendMessage('Hello, show me all users');

// REST API usage
async function sendChatMessage(prompt) {
  try {
    const response = await chatAPI.sendMessage(prompt);
    console.log('Response:', response);
    return response;
  } catch (error) {
    console.error('Error:', error);
  }
}

sendChatMessage('Get user data');
"""


def get_frontend_integration_example() -> str:
    """
    Get frontend integration example code
    
    Returns:
        Frontend integration example code
    """
    return FRONTEND_EXAMPLE


# CORS Configuration Helper
def get_cors_config() -> Dict[str, Any]:
    """
    Get recommended CORS configuration for frontend integration
    
    Returns:
        CORS configuration dictionary
    """
    return {
        "allow_origins": [
            "http://localhost:3000",
            "http://localhost:8080",
            "http://127.0.0.1:3000",
            "http://127.0.0.1:8080"
        ],
        "allow_credentials": True,
        "allow_methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["*"],
        "expose_headers": ["*"]
    }

