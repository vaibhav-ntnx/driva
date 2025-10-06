# DRIVA Chatbot API - Linux Setup Guide

## System Information
- **OS**: Linux (CentOS/RHEL based)
- **Python Version**: 3.9.20 (compatible with macOS Python 3.9.23)
- **Server**: Linux server running at `/home/nutanix/driva-main`

## Setup Completed ✓

### 1. Environment Setup
- ✅ Python virtual environment created (`venv/`)
- ✅ All dependencies installed from `requirements.txt`
- ✅ `.env` file created from `env.example`

### 2. Code Updates
- ✅ Fixed FastAPI deprecation warnings
- ✅ Updated from `@app.on_event()` to modern `lifespan` event handlers
- ✅ All components initialize successfully

## Running the Application

### Quick Start
Simply run:
```bash
./run_server.sh
```

### Manual Start
```bash
source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000
```

### With Auto-reload (Development)
```bash
source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## API Endpoints

### Health Check
```bash
curl http://localhost:8000/
curl http://localhost:8000/health
```

### Chat Endpoint
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Show me all users",
    "user_id": "test_user",
    "session_id": "test_session"
  }'
```

## Configuration

Edit the `.env` file to configure:
- **TOGETHER_AI_API_KEY**: Your Together AI API key
- **V4_API_BASE_URL**: Your V4 API base URL
- **V4_API_KEY**: Your V4 API key (if required)
- **APP_PORT**: Server port (default: 8000)
- **CORS_ORIGINS**: Allowed CORS origins

## Differences from macOS

### Python Version
- macOS: Python 3.9.23
- Linux: Python 3.9.20
- ✅ No compatibility issues detected

### Dependencies
All packages installed successfully without modification:
- FastAPI 0.109.2
- Uvicorn 0.27.1 with standard extensions
- Pydantic 2.6.4
- All other dependencies from requirements.txt

## Status
🟢 **Application is ready and running successfully!**

## Troubleshooting

### Port Already in Use
If port 8000 is already in use:
```bash
# Find process using port 8000
sudo lsof -i :8000

# Or change the port in .env
APP_PORT=8080
```

### Virtual Environment Issues
```bash
# Recreate virtual environment
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Permission Issues
```bash
# Make scripts executable
chmod +x start.sh run_server.sh
```

## Next Steps

1. **Configure API Keys**: Update `.env` with your actual API keys
2. **Test Endpoints**: Use the curl commands above or tools like Postman
3. **Production Setup**: Consider using systemd service or Docker
4. **Monitor Logs**: Check logs for any runtime issues

## Support

For issues or questions, refer to:
- `QUICKSTART.md` - Quick start guide
- `SETUP_COMPLETE.md` - Original setup documentation
- `PROJECT_STRUCTURE.md` - Project structure details

