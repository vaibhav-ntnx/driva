# Quick Start Guide - DRIVA Chatbot API

This guide will help you get the DRIVA Chatbot API up and running in minutes.

## Prerequisites

- Python 3.9 or higher
- pip (Python package manager)
- Together AI API key (get one from [Together AI](https://api.together.xyz))

## Quick Setup (5 minutes)

### 1. Setup Environment

```bash
# Navigate to project directory
cd /Users/vaibhav.sanap/driva/driva

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure API Keys

```bash
# Copy environment template
cp env.example .env

# Edit .env file and add your API keys
# Required: TOGETHER_AI_API_KEY
# Optional: V4_API_BASE_URL, V4_API_KEY
nano .env  # or use your preferred editor
```

### 3. Start the Server

```bash
# Option 1: Use the start script
./start.sh

# Option 2: Run directly with uvicorn
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Option 3: Run with Python
python main.py
```

### 4. Test the API

Open your browser and visit:
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

Or use curl:

```bash
# Health check
curl http://localhost:8000/health

# Send a chat message
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Show me all users"}'
```

## Project Structure

```
driva/
├── main.py                        # Main FastAPI application
├── together_ai_integration.py     # Together AI integration
├── v4_endpoints_integration.py    # V4 API endpoints handler
├── llama_agent.py                 # LLaMA Agent for intent detection
├── mcp_server.py                  # MCP Server for context management
├── frontend_integration.py        # WebSocket & frontend integration
├── config.py                      # Configuration management
├── utils.py                       # Utility functions
├── test_api.py                    # Test suite
├── requirements.txt               # Python dependencies
├── env.example                    # Environment variables template
├── start.sh                       # Start script
├── README.md                      # Full documentation
└── QUICKSTART.md                  # This file
```

## Testing

```bash
# Run all tests
pytest test_api.py -v

# Run specific test
pytest test_api.py::test_root_endpoint -v

# Run with coverage
pytest test_api.py --cov=. --cov-report=html
```

## Common Issues

### Issue: "Together AI API Error"
**Solution:** Make sure you've added your `TOGETHER_AI_API_KEY` in the `.env` file.

### Issue: "Port 8000 already in use"
**Solution:** Change the port in `.env` or kill the process using port 8000:
```bash
lsof -ti:8000 | xargs kill -9
```

### Issue: "Module not found"
**Solution:** Make sure you've activated the virtual environment:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

## API Usage Examples

### 1. Read Operation (GET data)
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Get all users"
  }'
```

### 2. Write Operation (POST data)
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Create a new user named John Doe with email john@example.com"
  }'
```

### 3. With Context
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Show my profile",
    "user_id": "user123",
    "context": {
      "user_location": "San Francisco"
    }
  }'
```

## Next Steps

1. **Configure V4 Endpoints**: Update `V4_API_BASE_URL` in `.env` to point to your V4 API server
2. **Test Integration**: Send test requests to verify Together AI and V4 API integration
3. **Customize Agent**: Modify `llama_agent.py` to add custom intent patterns and endpoint mappings
4. **Add Frontend**: Use `frontend_integration.py` for WebSocket-based real-time chat
5. **Deploy**: Follow deployment guidelines in README.md

## Team Contacts

- **Backend API**: @Vaibhav
- **Together AI Integration**: @alfaz
- **LLaMA Agent**: @abhishek.kumar5
- **MCP Server**: @alfaz, @aman.saraiya
- **Frontend Integration**: @md.shahnawaz

## Support

For detailed documentation, see [README.md](README.md)

For issues or questions, contact your team lead.

---

**Happy Coding! 🚀**

