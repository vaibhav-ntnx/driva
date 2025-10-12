# DRIVA Chatbot API

An AI-powered chatbot API built with FastAPI that processes user prompts, uses AI inference to determine intent, and executes appropriate actions through V4 endpoints.

## Features

- 🤖 **AI-Powered**: Integrates with Together AI for intelligent prompt processing
- 🎯 **Intent Detection**: Uses LLaMA Agent for understanding user intent
- 🔄 **Dynamic Actions**: Automatically executes read/write operations based on prompts
- 🌐 **RESTful API**: Built with FastAPI for high performance
- 📊 **MCP Server**: Model Context Protocol for managing conversation context
- 🔌 **V4 Integration**: Seamlessly integrates with existing V4 endpoints
- 📸 **Recovery Points API**: Full integration with Nutanix Data Protection (8 endpoints)

## Project Structure

```
driva/
├── main.py                          # Main FastAPI application
├── together_ai_integration.py       # Together AI integration (@alfaz)
├── v4_endpoints_integration.py      # V4 API endpoints handler (@Vaibhav)
├── llama_agent.py                   # LLaMA Agent implementation (@abhishek.kumar5)
├── mcp_server.py                    # MCP Server implementation (@alfaz @aman.saraiya)
├── config.py                        # Configuration management
├── requirements.txt                 # Python dependencies
├── env.example                      # Environment variables template
└── README.md                        # This file
```

## Installation

### Prerequisites

- Python 3.9 or higher
- pip (Python package manager)
- Together AI API key

### Setup Steps

1. **Clone the repository**
   ```bash
   cd /Users/vaibhav.sanap/driva/driva
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp env.example .env
   # Edit .env and add your API keys
   ```

5. **Run the application**
   ```bash
   python main.py
   # Or use uvicorn directly:
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

## Configuration

Edit the `.env` file to configure the application:

```env
# Required
TOGETHER_AI_API_KEY=your_together_ai_api_key_here
V4_API_BASE_URL=http://localhost:8080/api/v4

# Optional
APP_PORT=8000
LOG_LEVEL=INFO
```

## API Endpoints

### Health Check
```http
GET /
GET /health
```

### Chat Endpoint
```http
POST /api/chat
Content-Type: application/json

{
  "prompt": "Show me all users",
  "user_id": "optional_user_id",
  "session_id": "optional_session_id",
  "context": {}
}
```

**Response:**
```json
{
  "response": "AI model response",
  "action_type": "read",
  "executed_endpoint": "/users",
  "data": {},
  "success": true,
  "message": "Request processed successfully"
}
```

## Usage Examples

### Read Operation (GET)
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Get all users"
  }'
```

### Write Operation (POST)
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Create a new user named John Doe with email john@example.com"
  }'
```

## Development

### Running Tests
```bash
pytest
```

### Code Formatting
```bash
black .
```

### Linting
```bash
flake8 .
mypy .
```

## Recovery Points API Integration

✅ **Fully integrated with Nutanix Data Protection v4.0 APIs**

The application now includes complete integration with all Recovery Points (snapshots) APIs:

- List recovery points with filtering and pagination
- Get, create, and delete recovery points
- Restore VMs from recovery points
- Replicate recovery points to remote clusters
- Manage expiration times
- Get VM-specific recovery point details

**Documentation:**
- `RECOVERY_POINTS_API.md` - Complete API documentation
- `RECOVERY_POINTS_QUICK_REF.md` - Quick reference guide
- `V4_INTEGRATION_SUMMARY.md` - Integration summary

**Configuration:**
```bash
V4_API_BASE_URL=https://localhost:9440/api/dataprotection/v4.0/config
V4_USERNAME=admin
V4_PASSWORD=Nutanix.123
```

**Test:** `python3 v4_endpoints_integration.py`

## Implementation Tasks

- [x] Main FastAPI application structure
- [x] Together AI integration module
- [x] V4 endpoints integration
- [x] LLaMA Agent implementation
- [x] LLaMA Agent - Recovery Points support
- [x] MCP Server implementation
- [x] Recovery Points API integration (all 8 endpoints)
- [ ] Frontend chatbot integration (@md.shahnawaz)
- [ ] Streaming responses (SSE)
- [ ] Advanced entity extraction (NER)
- [ ] Multi-step action planning
- [ ] Authentication & Authorization
- [ ] Rate limiting
- [ ] Caching layer

## Team & Responsibilities

- **Backend API**: @Vaibhav
- **Together AI Integration**: @alfaz
- **V4 Endpoints Integration**: @Vaibhav
- **LLaMA Agent**: @abhishek.kumar5
- **MCP Server**: @alfaz, @aman.saraiya
- **Frontend Integration**: @md.shahnawaz

## Architecture

```
User Input (Prompt)
        ↓
   FastAPI Server
        ↓
Together AI Inference ←→ LLaMA Agent
        ↓                      ↓
   Intent Analysis      Action Planning
        ↓                      ↓
        └─────→ MCP Server ←───┘
                    ↓
          V4 Endpoints Handler
                    ↓
            Execute Action
                    ↓
            Return Response
```

## API Documentation

Once the server is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Troubleshooting

### Common Issues

1. **ModuleNotFoundError**: Make sure you've activated the virtual environment and installed all dependencies.
   ```bash
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Together AI API Error**: Verify your API key in the `.env` file.

3. **V4 Endpoints Connection Error**: Ensure the V4 API server is running and the `V4_API_BASE_URL` is correct.

## Contributing

1. Create a feature branch
2. Make your changes
3. Write/update tests
4. Submit a pull request

## License

[Add your license information here]

## Contact

For questions or support, contact the team members listed above.

