# DRIVA Chatbot API - Project Structure

## Overview

This document provides a detailed breakdown of the project structure and the purpose of each file.

## Project Files

### Core Application Files

#### `main.py`
**Purpose**: Main FastAPI application entry point  
**Owner**: @Vaibhav  
**Key Features**:
- FastAPI application setup with CORS middleware
- Main `/api/chat` endpoint for processing user prompts
- Health check endpoints (`/`, `/health`)
- Integration of all components (Together AI, V4 Endpoints, LLaMA Agent, MCP Server)
- Request/Response models with Pydantic

**Key Endpoints**:
- `GET /` - Health check
- `GET /health` - Detailed health status
- `POST /api/chat` - Main chat endpoint

---

#### `together_ai_integration.py`
**Purpose**: Integration with Together AI inference API  
**Owner**: @alfaz  
**Key Features**:
- `TogetherAIClient` class for API communication
- Async HTTP client using httpx
- Model inference with customizable parameters (temperature, max_tokens)
- System message construction with context
- Error handling and logging

**Key Methods**:
- `get_inference()` - Send prompt to AI model and get response
- `_build_system_message()` - Construct system prompt with context

---

#### `v4_endpoints_integration.py`
**Purpose**: Integration with existing V4 API endpoints  
**Owner**: @Vaibhav  
**Key Features**:
- `V4EndpointsHandler` class for API communication
- Support for READ (GET), WRITE (POST/PUT/PATCH), and DELETE operations
- Async HTTP client with configurable base URL and authentication
- Standardized error handling

**Key Methods**:
- `execute_read_action()` - Execute GET requests
- `execute_write_action()` - Execute POST/PUT/PATCH requests
- `execute_delete_action()` - Execute DELETE requests
- `get_available_endpoints()` - Discover available endpoints

---

#### `llama_agent.py`
**Purpose**: Agentic approach for intent detection and action planning  
**Owner**: @abhishek.kumar5  
**Key Features**:
- `LLaMAAgent` class for intelligent prompt analysis
- Intent pattern matching (read, write, delete actions)
- Entity extraction (IDs, emails, names, dates)
- Endpoint mapping based on action type and entities
- Confidence scoring

**Key Methods**:
- `analyze_intent()` - Analyze user prompt and determine action
- `_determine_action_type()` - Classify intent as read/write/delete
- `_extract_entities()` - Extract entities from prompt
- `_map_to_endpoint()` - Map action to specific V4 endpoint
- `plan_multi_step_action()` - Plan complex multi-step actions

---

#### `mcp_server.py`
**Purpose**: Model Context Protocol server implementation  
**Owners**: @alfaz, @aman.saraiya  
**Key Features**:
- `MCPServer` class for context and state management
- Session management (create, get, close)
- Context storage and retrieval
- Message handling with custom handlers
- Broadcasting capabilities

**Key Methods**:
- `process_message()` - Process incoming MCP messages
- `_handle_create_session()` - Create new session
- `_handle_update_context()` - Store conversation context
- `_handle_get_context()` - Retrieve context history
- `register_handler()` - Register custom message handlers
- `broadcast_notification()` - Send notifications to sessions

---

#### `frontend_integration.py`
**Purpose**: WebSocket and real-time frontend integration  
**Owner**: @md.shahnawaz  
**Key Features**:
- `ConnectionManager` class for WebSocket connections
- Real-time message handling
- JavaScript/TypeScript client examples
- CORS configuration helpers

**Key Methods**:
- `connect()` - Accept WebSocket connection
- `send_personal_message()` - Send to specific client
- `broadcast()` - Send to all connected clients
- `get_frontend_integration_example()` - Get client code examples

**Includes**: Frontend JavaScript example for WebSocket and REST API integration

---

### Configuration & Utility Files

#### `config.py`
**Purpose**: Centralized configuration management  
**Key Features**:
- Pydantic Settings for environment variables
- Application settings (host, port, environment)
- API credentials (Together AI, V4 API)
- CORS, session, database, and Redis configuration
- Global settings instance

---

#### `utils.py`
**Purpose**: Common utility functions  
**Key Features**:
- Logging setup
- Input sanitization
- JSON parsing
- Error/success response builders
- Text manipulation (truncate, extract keywords)
- Email validation
- Dictionary merging

**Key Functions**:
- `setup_logging()` - Configure logging
- `sanitize_input()` - Clean user input
- `parse_json_safely()` - Safe JSON parsing
- `build_error_response()` - Standardized error responses
- `build_success_response()` - Standardized success responses
- `validate_email()` - Email format validation
- `extract_keywords()` - Extract keywords from text

---

### Testing & Development Files

#### `test_api.py`
**Purpose**: Test suite for API and components  
**Key Features**:
- Pytest-based async tests
- Endpoint testing (health checks, chat)
- Component initialization tests
- Unit tests for utilities
- Integration tests

**Test Categories**:
- API endpoint tests
- Component initialization tests
- LLaMA Agent logic tests
- MCP Server functionality tests
- Utility function tests

---

### Configuration Files

#### `requirements.txt`
**Purpose**: Python package dependencies  
**Includes**:
- FastAPI and Uvicorn (web framework)
- httpx (async HTTP client)
- Pydantic (data validation)
- python-dotenv (environment variables)
- together (Together AI SDK)
- pytest (testing framework)
- Development tools (black, flake8, mypy)

---

#### `env.example`
**Purpose**: Environment variables template  
**Variables**:
- Together AI configuration (API key, base URL, model)
- V4 API configuration (base URL, API key)
- Application settings (host, port, environment)
- CORS origins
- Session configuration
- Optional: Database URL, Redis URL

---

#### `.gitignore`
**Purpose**: Git ignore patterns  
**Excludes**:
- Python cache files (`__pycache__`, `*.pyc`)
- Virtual environments (`venv/`, `env/`)
- Environment files (`.env`)
- IDE files (`.vscode/`, `.idea/`)
- Test and coverage files
- Logs and temporary files

---

### Documentation Files

#### `README.md`
**Purpose**: Comprehensive project documentation  
**Sections**:
- Project overview and features
- Installation and setup instructions
- API endpoint documentation
- Usage examples (curl commands)
- Development guidelines
- Team responsibilities
- Architecture diagram
- Troubleshooting guide

---

#### `QUICKSTART.md`
**Purpose**: Quick start guide for getting up and running  
**Sections**:
- 5-minute setup guide
- Prerequisites
- Configuration steps
- Testing commands
- Common issues and solutions
- API usage examples
- Next steps

---

#### `PROJECT_STRUCTURE.md` (This File)
**Purpose**: Detailed breakdown of project structure  
**Content**: File-by-file documentation

---

### Scripts

#### `start.sh`
**Purpose**: Convenience script to start the application  
**Features**:
- Virtual environment setup
- Dependency installation
- Environment validation
- Server startup with uvicorn

**Usage**: `./start.sh`

---

## File Dependency Graph

```
main.py
├── together_ai_integration.py
├── v4_endpoints_integration.py
├── llama_agent.py
├── mcp_server.py
├── config.py
└── utils.py

frontend_integration.py (optional, for WebSocket support)

test_api.py (testing all components)
```

## Implementation Status

| Component | Status | Owner |
|-----------|--------|-------|
| Main FastAPI Application | ✅ Complete | @Vaibhav |
| Together AI Integration | ✅ Complete | @alfaz |
| V4 Endpoints Integration | ✅ Complete | @Vaibhav |
| LLaMA Agent | ✅ Complete | @abhishek.kumar5 |
| MCP Server | ✅ Complete | @alfaz, @aman.saraiya |
| Frontend Integration | 🔄 Template Ready | @md.shahnawaz |
| Tests | ✅ Complete | All |
| Documentation | ✅ Complete | All |

## Next Steps

1. **Configure Environment**: Copy `env.example` to `.env` and add API keys
2. **Test Locally**: Run `./start.sh` and test with curl or browser
3. **V4 Integration**: Connect to actual V4 API endpoints
4. **Frontend Development**: Use `frontend_integration.py` as reference
5. **Deploy**: Choose deployment platform (Docker, AWS, GCP, etc.)

## Development Workflow

1. Make changes to relevant module(s)
2. Run tests: `pytest test_api.py -v`
3. Check linting: `black .` and `flake8 .`
4. Test locally: `./start.sh`
5. Commit changes with descriptive message

## Contact & Support

For questions about specific components, contact the respective owner listed above.

---

**Last Updated**: October 6, 2025

