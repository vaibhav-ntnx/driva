# NAI (Nutanix AI) Integration Guide

## Overview

This document describes the NAI (Nutanix AI) platform integration for the DRIVA application. The integration allows switching between Together AI and Nutanix AI as inference providers through a simple configuration change.

## Architecture

### Components

1. **`nai_integration.py`** - NAI client module
   - Handles communication with Nutanix AI endpoints
   - Supports async operations with httpx
   - SSL verification disabled by default (matching production curl requirements)

2. **`config.py`** - Updated with NAI settings
   - Added `ai_provider` setting for provider selection
   - NAI configuration variables (API key, base URL, model)

3. **`main.py`** - Updated server with dynamic AI provider
   - Conditionally initializes AI client based on config
   - Transparent switching between providers

## Configuration

### Environment Variables

Add the following to your `.env` file:

```bash
# AI Provider Selection
AI_PROVIDER=nai  # Options: together_ai, nai

# NAI Configuration
NAI_API_KEY=your_nai_api_key_here
NAI_BASE_URL=https://nai-dre.beta.p10y.ntnxdpro.com/api/v1
NAI_MODEL=llama-70b-4b-objects
```

### Switching AI Providers

To switch between AI providers, simply change the `AI_PROVIDER` variable:

- **Use Together AI**: `AI_PROVIDER=together_ai`
- **Use Nutanix AI**: `AI_PROVIDER=nai`

No code changes required - just restart the server!

## API Reference

### NAIClient Class

```python
from nai_integration import NAIClient

client = NAIClient()
```

#### Methods

##### `get_inference()`

Get inference from NAI model.

**Parameters:**
- `prompt` (str): User's input prompt
- `context` (Optional[Dict]): Additional context for the prompt
- `temperature` (float): Model temperature (0.0 to 1.0), default: 0.7
- `max_tokens` (int): Maximum tokens in response, default: 256
- `stream` (bool): Whether to stream the response, default: False

**Returns:**
Dictionary containing:
- `text` (str): Generated text
- `model` (str): Model used
- `usage` (dict): Token usage statistics
- `finish_reason` (str): Completion reason

**Example:**
```python
response = await client.get_inference(
    prompt="Explain Deep Neural Networks",
    context={"application": "DRIVA"},
    max_tokens=256
)
print(response["text"])
```

##### `close()`

Close the HTTP client connection.

```python
await client.close()
```

## NAI API Details

### Endpoint

```
POST https://nai-dre.beta.p10y.ntnxdpro.com/api/v1/chat/completions
```

### Request Format

```json
{
  "model": "llama-70b-4b-objects",
  "messages": [
    {
      "role": "system",
      "content": "System message with context"
    },
    {
      "role": "user",
      "content": "User prompt"
    }
  ],
  "max_tokens": 256,
  "temperature": 0.7,
  "stream": false
}
```

### Response Format

```json
{
  "choices": [
    {
      "message": {
        "content": "Generated text response"
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 50,
    "completion_tokens": 100,
    "total_tokens": 150
  }
}
```

### Authentication

Bearer token authentication via Authorization header:
```
Authorization: Bearer YOUR_NAI_API_KEY
```

### SSL Verification

SSL verification is **disabled by default** (`verify=False`) to match production curl requirements with the `-k` flag.

## Testing

### Direct Client Test

Test the NAI client directly:

```bash
python nai_integration.py
```

### Integration Test

Run the comprehensive integration test:

```bash
python test_nai_integration.py
```

### Server Test

1. Start the server:
   ```bash
   python main.py
   # or
   ./start.sh
   ```

2. Check health endpoint:
   ```bash
   curl http://localhost:8000/health
   ```
   
   Response should show:
   ```json
   {
     "status": "healthy",
     "ai_provider": "nai",
     "components": {
       "ai_client": true,
       "v4_handler": true,
       "llama_agent": true,
       "mcp_server": true
     }
   }
   ```

3. Test chat endpoint:
   ```bash
   curl -X POST http://localhost:8000/api/chat \
     -H "Content-Type: application/json" \
     -d '{
       "prompt": "What are recovery points?",
       "context": {"application": "DRIVA"}
     }'
   ```

## Comparison: Together AI vs NAI

| Feature | Together AI | NAI (Nutanix AI) |
|---------|------------|------------------|
| Base URL | `https://api.together.xyz/v1` | `https://nai-dre.beta.p10y.ntnxdpro.com/api/v1` |
| SSL Verification | Enabled | Disabled (default) |
| Default Model | `meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo` | `llama-70b-4b-objects` |
| Endpoint | `/chat/completions` | `/chat/completions` |
| API Format | OpenAI-compatible | OpenAI-compatible |
| Authentication | Bearer token | Bearer token |

## Integration Flow

```
User Request → FastAPI Server → AI Client (NAI/Together AI)
                ↓
          LLaMA Agent (analyzes intent)
                ↓
          V4 Handler (executes action)
                ↓
          Response → User
```

## Troubleshooting

### Common Issues

1. **SSL Certificate Error**
   - Already handled: SSL verification is disabled by default
   - If issues persist, check network/firewall settings

2. **API Key Not Found**
   - Ensure `NAI_API_KEY` is set in `.env` file
   - Verify `.env` file is in the project root
   - Check file permissions

3. **Connection Timeout**
   - Default timeout: 30 seconds
   - Check network connectivity to NAI endpoint
   - Verify NAI service is accessible

4. **Wrong AI Provider**
   - Check `AI_PROVIDER` value in `.env`
   - Restart the server after changing config
   - Verify with `/health` endpoint

### Debug Logging

Enable debug logging to troubleshoot issues:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Security Considerations

1. **API Keys**: Never commit API keys to version control
2. **SSL**: Consider enabling SSL verification in production if certificates are properly configured
3. **Environment Variables**: Use `.env` files for local development, secure vaults for production

## Future Enhancements

- [ ] Add streaming support for real-time responses
- [ ] Implement retry logic with exponential backoff
- [ ] Add response caching for improved performance
- [ ] Support multiple NAI models
- [ ] Add usage monitoring and analytics
- [ ] Implement rate limiting
- [ ] Add fallback to Together AI if NAI is unavailable

## Support

For issues or questions:
- Check the logs: `server.log`
- Run integration tests: `python test_nai_integration.py`
- Contact: @alfaz (NAI integration owner)

---

**Last Updated**: October 2025  
**Version**: 1.0.0

