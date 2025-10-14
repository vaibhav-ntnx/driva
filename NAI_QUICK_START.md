# NAI Integration - Quick Start Guide

## ✅ Integration Complete!

The NAI (Nutanix AI) platform is now fully integrated into the DRIVA application with config-based switching between AI providers.

## 🚀 Quick Setup

### 1. Configure Your .env File

```bash
# Switch to NAI
AI_PROVIDER=nai

# NAI Credentials
NAI_API_KEY=your_actual_api_key_here
NAI_BASE_URL=https://nai-dre.beta.p10y.ntnxdpro.com/api/v1
NAI_MODEL=llama-70b-4b-objects
```

### 2. Start the Server

```bash
# Option 1: Using the start script
./start.sh

# Option 2: Direct Python
source venv/bin/activate
python main.py
```

### 3. Verify the Integration

```bash
# Check health endpoint
curl http://localhost:8000/health

# Expected response:
{
  "status": "healthy",
  "ai_provider": "nai",  # ← Should show "nai"
  "components": {
    "ai_client": true,
    "v4_handler": true,
    "llama_agent": true,
    "mcp_server": true
  }
}
```

### 4. Test Chat Endpoint

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Explain recovery points in simple terms",
    "context": {"application": "DRIVA"}
  }'
```

## 🔄 Switching Between AI Providers

### Use Nutanix AI (NAI)
```bash
AI_PROVIDER=nai
```

### Use Together AI
```bash
AI_PROVIDER=together_ai
```

**Note**: Restart the server after changing `AI_PROVIDER`

## 📊 What Was Integrated

| Component | File | Description |
|-----------|------|-------------|
| NAI Client | `nai_integration.py` | NAI API communication module |
| Configuration | `config.py` | Added NAI settings & provider selection |
| Main Server | `main.py` | Dynamic AI client initialization |
| Environment | `env.example` | NAI configuration templates |
| Tests | `test_nai_integration.py` | Integration test suite |
| Documentation | `NAI_INTEGRATION_GUIDE.md` | Complete integration guide |

## ✨ Key Features

- ✅ **Config-based switching** - Change AI provider via environment variable
- ✅ **SSL verification disabled** - Works with NAI production endpoints
- ✅ **Compatible API** - Same interface as Together AI client
- ✅ **Async support** - Full async/await implementation
- ✅ **Error handling** - Comprehensive error logging
- ✅ **Token usage tracking** - Monitors API token consumption

## 🧪 Test Results

```
✅ NAI Client: PASSED
✅ Server Integration: PASSED
✅ Configuration Loading: PASSED
✅ No Linter Errors: PASSED
```

## 📝 API Usage Example

```python
from nai_integration import NAIClient

# Initialize client
client = NAIClient()

# Get inference
response = await client.get_inference(
    prompt="What are recovery points?",
    context={"application": "DRIVA"},
    max_tokens=256,
    temperature=0.7
)

print(response["text"])

# Clean up
await client.close()
```

## 🔍 Troubleshooting

### Issue: 404 Error
**Solution**: Make sure `NAI_BASE_URL` doesn't include `/chat/completions`
```bash
✅ Correct: NAI_BASE_URL=https://nai-dre.beta.p10y.ntnxdpro.com/api/v1
❌ Wrong: NAI_BASE_URL=https://nai-dre.beta.p10y.ntnxdpro.com/api/v1/chat/completions
```

### Issue: API Key Not Found
**Solution**: Check your `.env` file exists and has the correct key
```bash
# Verify .env file
cat .env | grep NAI_API_KEY
```

### Issue: Wrong Provider Active
**Solution**: Verify AI_PROVIDER setting and restart
```bash
# Check current provider
curl http://localhost:8000/health | jq '.ai_provider'
```

## 📚 Further Reading

- **Full Documentation**: See `NAI_INTEGRATION_GUIDE.md`
- **Test Suite**: Run `python test_nai_integration.py`
- **Original Integration**: See `together_ai_integration.py`

---

**Integration Date**: October 2025  
**Owner**: @alfaz  
**Status**: ✅ Production Ready

