# MCP Server - Recovery Points Integration

## Overview

The MCP (Model Context Protocol) Server has been updated to serve recovery point queries and operations. It now integrates directly with the V4 Endpoints Handler and LLaMA Agent to provide intelligent recovery point management.

---

## ✅ What's New

### **1. MCP Server Enhancements**

**New Constructor:**
```python
class MCPServer:
    def __init__(self, v4_handler=None, llama_agent=None):
        """Initialize MCP Server with recovery points support"""
```

**New Features:**
- Recovery points operation handlers
- Natural language query processing
- Session-based caching
- Operation context tracking
- Task ID management

### **2. Main.py Integration**

**Updated Flow:**
1. Receive user prompt via `/api/chat`
2. Get AI inference from Together AI
3. Use LLaMA Agent to determine method
4. Execute specific V4 handler method (not just generic endpoints)
5. Return structured response with task IDs

### **3. New MCP Handlers**

| Handler | Description | Action |
|---------|-------------|--------|
| `query_recovery_points` | Natural language query | Uses LLaMA Agent |
| `list_recovery_points` | List all recovery points | Direct V4 call |
| `get_recovery_point` | Get specific recovery point | Direct V4 call |
| `create_recovery_point` | Create new snapshot | Direct V4 call |
| `delete_recovery_point` | Delete snapshot | Direct V4 call |
| `restore_recovery_point` | Restore from snapshot | Direct V4 call |
| `replicate_recovery_point` | Replicate to remote | Direct V4 call |

---

## Usage Examples

### **1. Natural Language Query via MCP**

```python
from mcp_server import MCPServer, MCPMessage, MCPMessageType

# Initialize MCP server with handlers
mcp_server = MCPServer(v4_handler=v4_handler, llama_agent=llama_agent)

# Create a natural language query
message = MCPMessage(
    message_type=MCPMessageType.REQUEST.value,
    content={
        "action": "query_recovery_points",
        "query": "List all snapshots from the last week"
    },
    session_id="user-session-123"
)

# Process the message
response = await mcp_server.process_message(message)

print(response.content)
# Output: {
#     "success": True,
#     "intent": {"action_type": "read", "method": "list_recovery_points", ...},
#     "result": {"success": True, "data": [...]}
# }
```

### **2. List Recovery Points via MCP**

```python
message = MCPMessage(
    message_type=MCPMessageType.REQUEST.value,
    content={
        "action": "list_recovery_points",
        "parameters": {
            "limit": 10,
            "page": 0
        }
    },
    session_id="user-session-123"
)

response = await mcp_server.process_message(message)
```

### **3. Create Recovery Point via MCP**

```python
message = MCPMessage(
    message_type=MCPMessageType.REQUEST.value,
    content={
        "action": "create_recovery_point",
        "recovery_point_data": {
            "name": "my-backup",
            "vmRecoveryPoints": [{"vmExtId": "vm-123"}]
        },
        "request_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6"
    },
    session_id="user-session-123"
)

response = await mcp_server.process_message(message)
# Returns: {"success": True, "task_id": "...", ...}
```

### **4. Delete Recovery Point via MCP**

```python
message = MCPMessage(
    message_type=MCPMessageType.REQUEST.value,
    content={
        "action": "delete_recovery_point",
        "ext_id": "abc-123-def"
    },
    session_id="user-session-123"
)

response = await mcp_server.process_message(message)
```

### **5. Restore from Recovery Point via MCP**

```python
message = MCPMessage(
    message_type=MCPMessageType.REQUEST.value,
    content={
        "action": "restore_recovery_point",
        "ext_id": "abc-123-def",
        "restore_config": {
            "vmRecoveryPointRestoreOverrides": [
                {"vmRecoveryPointExtId": "vm-rp-123", "name": "restored-vm"}
            ]
        }
    },
    session_id="user-session-123"
)

response = await mcp_server.process_message(message)
```

### **6. Replicate Recovery Point via MCP**

```python
message = MCPMessage(
    message_type=MCPMessageType.REQUEST.value,
    content={
        "action": "replicate_recovery_point",
        "ext_id": "abc-123-def",
        "replication_config": {
            "targetAvailabilityZoneExtId": "cluster-456"
        }
    },
    session_id="user-session-123"
)

response = await mcp_server.process_message(message)
```

---

## Main.py Integration

### **Updated Chat Endpoint Flow**

```python
@app.post("/api/chat")
async def process_chat(request: ChatRequest):
    # 1. Get AI inference
    model_response = await together_ai_client.get_inference(
        prompt=request.prompt,
        context=request.context
    )
    
    # 2. Analyze intent with LLaMA Agent
    agent_decision = await llama_agent.analyze_intent(
        user_prompt=request.prompt,
        model_response=model_response
    )
    
    # 3. Execute specific method if detected
    if agent_decision.get("method"):
        method_name = agent_decision["method"]
        method = getattr(v4_handler, method_name)
        result = await method(**kwargs)
    # 4. Fallback to generic endpoints
    else:
        result = await v4_handler.execute_read_action(...)
    
    # 5. Return response
    return ChatResponse(...)
```

### **Natural Language Examples**

| User Says | Main.py Processes | Result |
|-----------|-------------------|--------|
| "List all snapshots" | `list_recovery_points(limit=100)` | List of recovery points |
| "Show me snapshot abc-123" | `get_recovery_point_by_id('abc-123')` | Recovery point details |
| "Create a snapshot" | `create_recovery_point(data)` | Task ID |
| "Delete snapshot xyz" | `delete_recovery_point_by_id('xyz')` | Task ID |
| "Restore from abc-123" | `restore_from_recovery_point('abc-123')` | Task ID |

---

## Features

### **1. Natural Language Processing**

The MCP server now supports natural language queries through the `query_recovery_points` handler:

```python
# User asks in natural language
query = "Show me the first 5 snapshots"

# MCP processes with LLaMA Agent
intent = await llama_agent.analyze_intent(query, ...)

# Executes the right method
result = await v4_handler.list_recovery_points(limit=5)
```

### **2. Session-Based Caching**

Recovery point list/get operations are cached per session:

```python
# First call - hits API
result1 = await mcp_server.process_message(list_message)

# Cached result available
cache_key = f"{session_id}_list"
cached_data = mcp_server.recovery_points_cache[cache_key]
```

### **3. Operation Context Tracking**

All write operations (create, delete, restore, replicate) are tracked in session context:

```python
# After operation
context_entry = {
    "timestamp": "2025-10-12T...",
    "type": "recovery_point_operation",
    "operation": "create_recovery_point",
    "task_id": "task-123",
    "success": True,
    "endpoint": "/recovery-points"
}

# Retrieve operation history
context = mcp_server.context_store[session_id]
```

### **4. Task ID Management**

All async operations return task IDs for monitoring:

```python
response = await mcp_server.process_message(create_message)
task_id = response.content["result"]["task_id"]
# Monitor task progress with this ID
```

---

## API Response Format

### **Success Response**

```python
{
    "success": True,
    "intent": {
        "action_type": "read",
        "endpoint": "/recovery-points",
        "method": "list_recovery_points",
        "parameters": {"limit": 10},
        "confidence": 0.9
    },
    "result": {
        "success": True,
        "data": [...],
        "endpoint": "/recovery-points"
    }
}
```

### **Error Response**

```python
{
    "success": False,
    "error": "Error message",
    "intent": {...}  # May or may not be present
}
```

### **Task-Based Response**

```python
{
    "success": True,
    "task_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
    "data": {...},
    "endpoint": "/recovery-points"
}
```

---

## Session Management

### **Session Stats with Recovery Points**

```python
stats = mcp_server.get_session_stats()

# Returns:
{
    "active_sessions": 5,
    "total_context_entries": 150,
    "sessions": ["session-1", "session-2", ...],
    "recovery_points_cached": 10  # ← NEW
}
```

### **Session Context for Recovery Points**

```python
# Get session context
message = MCPMessage(
    message_type=MCPMessageType.REQUEST.value,
    content={"action": "get_context", "limit": 20},
    session_id="user-session-123"
)

response = await mcp_server.process_message(message)

# Response includes recovery point operations
{
    "success": True,
    "context": [
        {
            "timestamp": "2025-10-12T10:30:00",
            "type": "recovery_point_operation",
            "operation": "create_recovery_point",
            "task_id": "task-123",
            "success": True
        },
        ...
    ]
}
```

---

## Error Handling

### **Handler Not Initialized**

```python
# If v4_handler or llama_agent not provided
{
    "success": False,
    "error": "Recovery Points handlers not initialized"
}
```

### **Missing Required Parameters**

```python
# If ext_id not provided for get/delete/restore operations
{
    "success": False,
    "error": "ext_id is required"
}
```

### **Method Not Found**

```python
# If LLaMA Agent suggests unknown method
{
    "success": False,
    "error": "Method xyz not found in V4 handler"
}
```

---

## Architecture

```
User Input
    ↓
FastAPI Endpoint (/api/chat)
    ↓
Together AI (inference)
    ↓
LLaMA Agent (intent analysis)
    ├── Detects: action_type, method, parameters
    ↓
Main.py
    ├── Checks for specific method
    ├── Calls V4 handler method directly
    ↓
V4 Endpoints Handler
    ├── list_recovery_points()
    ├── get_recovery_point_by_id()
    ├── create_recovery_point()
    └── etc.
    ↓
Nutanix API

Parallel Path (for MCP clients):

MCP Client
    ↓
MCP Server
    ├── query_recovery_points (natural language)
    │   └── Uses LLaMA Agent → V4 Handler
    ├── list_recovery_points (direct)
    │   └── V4 Handler
    └── create/delete/restore/replicate (direct)
        └── V4 Handler
    ↓
Session Context & Cache
```

---

## Testing

### **Test MCP Recovery Points Handlers**

```python
from mcp_server import MCPServer
from v4_endpoints_integration import V4EndpointsHandler
from llama_agent import LLaMAAgent

# Initialize components
v4_handler = V4EndpointsHandler()
llama_agent = LLaMAAgent()
mcp_server = MCPServer(v4_handler=v4_handler, llama_agent=llama_agent)

# Test natural language query
message = MCPMessage(
    message_type=MCPMessageType.REQUEST.value,
    content={
        "action": "query_recovery_points",
        "query": "List all snapshots"
    },
    session_id="test-session"
)

response = await mcp_server.process_message(message)
print(response.content)
```

### **Test Main.py Integration**

```bash
# Start the server
./run_server.sh

# Test recovery point query
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "List all snapshots"
  }'

# Test specific operation
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Get recovery point abc-123-def"
  }'
```

---

## Configuration

No additional configuration needed! The integration works automatically once:

1. V4EndpointsHandler is initialized
2. LLaMAAgent is initialized
3. MCPServer is initialized with both handlers

```python
# In main.py startup
v4_handler = V4EndpointsHandler()
llama_agent = LLaMAAgent()
mcp_server = MCPServer(v4_handler=v4_handler, llama_agent=llama_agent)
```

---

## Benefits

✅ **Unified Interface** - One MCP server handles all recovery point operations  
✅ **Natural Language** - Users can query in plain English  
✅ **Session Context** - Operations tracked per session  
✅ **Caching** - Improved performance for repeated queries  
✅ **Task Tracking** - All async operations return task IDs  
✅ **Backward Compatible** - Existing MCP functionality preserved  
✅ **Type Safe** - Full type hints throughout  

---

## Summary

**MCP Server Capabilities:**
- ✅ 7 Recovery Points Handlers
- ✅ Natural Language Query Support
- ✅ Session-Based Caching
- ✅ Operation Context Tracking
- ✅ Task ID Management
- ✅ Integrated with LLaMA Agent
- ✅ Direct V4 Handler Integration

**Main.py Enhancements:**
- ✅ Method-Based Execution (not just generic endpoints)
- ✅ Intelligent Data Mapping (recovery_point_data, restore_config, etc.)
- ✅ Comprehensive Error Handling
- ✅ Detailed Logging

**Status**: 🟢 **Fully Integrated and Ready!**

---

**Last Updated**: October 12, 2025  
**Version**: 1.0  
**Test Status**: ✅ No Linting Errors

