# Response Formatting Documentation

## Overview

The DRIVA chatbot now returns **human-readable responses** instead of raw JSON data. This enhancement uses a hybrid approach:
- **Template-based formatting** for write operations (fast and consistent)
- **LLM summarization** for read operations (natural language summaries)
- **User-friendly error messages** processed through LLM

## Implementation

### New Component: ResponseFormatter

**File:** `response_formatter.py`

This module handles all response formatting with these key features:

#### 1. Write Operation Templates

For POST/PUT/PATCH/DELETE operations, predefined templates are used:

```python
# Example: Restore operation
"✓ Restore operation initiated successfully. Task ID: abc-123. You can track the progress using this task ID."

# Example: Create recovery point
"✓ Recovery point creation initiated successfully. Task ID: xyz-456. The snapshot is being created."
```

#### 2. Read Operation Summarization

For GET operations, LLM generates natural language summaries:

**Input:** Raw recovery point JSON data
**Output:** "Found 3 recovery points created today. The most recent one (ID: rp-001) was created at 10:30 AM and includes 5 VMs from cluster-uuid-123."

**Key fields highlighted:**
- VM UUID
- VM creation time
- Cluster UUID

#### 3. Error Message Processing

Errors are converted to user-friendly messages:

**Before:** `HTTP 404 - {"error": "RecoveryPoint not found", "details": "extId xyz does not exist"}`
**After:** `✗ The recovery point you're looking for doesn't exist. Please check the ID and try again.`

## API Response Changes

### Before (Raw JSON)
```json
{
  "response": "**Response**\n\n* **Intent**: Modify Data...",
  "action_type": "restore",
  "executed_endpoint": "/recovery-points",
  "data": {
    "data": {
      "$reserved": {"$fv": "v4.r2"},
      "$objectType": "prism.v4.config.TaskReference",
      "extId": "ZXJnb24=:fb23653e-9e77-49cf-87b8-96f8de3022e2"
    },
    ...
  },
  "success": true,
  "message": "Request processed successfully"
}
```

### After (Human-Readable)
```json
{
  "response": "✓ Restore operation initiated successfully. Task ID: ZXJnb24=:fb23653e-9e77-49cf-87b8-96f8de3022e2. You can track the progress using this task ID.",
  "action_type": "restore",
  "executed_endpoint": "/recovery-points",
  "success": true
}
```

## Usage Examples

### 1. Restore Operation

**User Input:**
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"prompt":"restore a313d080-6ebb-4549-bacd-59b89e90b45e"}'
```

**Response:**
```json
{
  "response": "✓ Restore operation initiated successfully. Task ID: fb23653e-9e77-49cf-87b8-96f8de3022e2. You can track the progress using this task ID.",
  "action_type": "restore",
  "executed_endpoint": "/recovery-points/a313d080-6ebb-4549-bacd-59b89e90b45e/$actions/restore",
  "success": true
}
```

### 2. List Recovery Points

**User Input:**
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"prompt":"show me all recovery points"}'
```

**Response:**
```json
{
  "response": "Found 12 recovery points across your clusters. The most recent 5 include:\n1. Recovery Point rp-001 created on 2024-10-13 at 10:30 AM for cluster cls-123\n2. Recovery Point rp-002 created on 2024-10-13 at 09:15 AM for cluster cls-123\n...",
  "action_type": "read",
  "executed_endpoint": "/recovery-points",
  "success": true
}
```

### 3. Get Specific Recovery Point

**User Input:**
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"prompt":"get details of recovery point rp-001"}'
```

**Response:**
```json
{
  "response": "Recovery Point Details:\n- VM UUID: vm-uuid-123\n- Created: 2024-10-13 10:30:00 UTC\n- Cluster UUID: cluster-uuid-456\n- Size: 50GB\n- Status: Ready",
  "action_type": "read",
  "executed_endpoint": "/recovery-points/rp-001",
  "success": true
}
```

### 4. Error Case

**User Input:**
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"prompt":"restore invalid-uuid"}'
```

**Response:**
```json
{
  "response": "✗ We couldn't find the recovery point you're trying to restore. Please verify the ID is correct and the recovery point exists in your system.",
  "action_type": "restore",
  "executed_endpoint": "/recovery-points/invalid-uuid/$actions/restore",
  "success": false
}
```

## Architecture

### Flow Diagram

```
User Prompt
    ↓
AI Client (Together AI / NAI)
    ↓
LLaMA Agent (Intent Analysis)
    ↓
V4 Endpoints Handler (Execute API Call)
    ↓
Response Formatter ← AI Client (for summarization)
    ↓
Human-Readable Response
```

### Component Integration

1. **main.py** - Main FastAPI application
   - Receives user prompt
   - Orchestrates the flow
   - Returns formatted response

2. **response_formatter.py** - Response formatting logic
   - Templates for write operations
   - LLM summarization for read operations
   - Error message processing

3. **v4_endpoints_integration.py** - V4 API integration
   - Executes API calls
   - Returns raw results

4. **llama_agent.py** - Intent analysis
   - Determines action type
   - Identifies method and parameters

## Configuration

### Environment Variables

No additional environment variables are required. The response formatter uses the existing AI client (Together AI or NAI) configured via:

- `AI_PROVIDER` - "together" or "nai"
- `TOGETHER_AI_API_KEY` or `NAI_API_KEY`
- Model configuration from respective clients

### Customization

#### Add New Templates

Edit `response_formatter.py` and add to `WRITE_TEMPLATES`:

```python
WRITE_TEMPLATES = {
    "your_new_method": {
        "success": "✓ Your success message with {task_id}",
        "error": "✗ Your error message with {error_message}"
    }
}
```

#### Customize Summarization Prompts

Edit `response_formatter.py` and add to `READ_SUMMARY_PROMPTS`:

```python
READ_SUMMARY_PROMPTS = {
    "your_method_name": """Your custom prompt template.
Focus on: specific fields you want highlighted.

Data: {data}

Provide a summary."""
}
```

## Benefits

### 1. **User Experience**
- Easy to understand responses
- No need to parse JSON
- Clear success/error messages

### 2. **Performance**
- Fast template-based responses for write operations
- Selective LLM use for complex read data

### 3. **Maintainability**
- Centralized formatting logic
- Easy to update templates
- Consistent response format

### 4. **Flexibility**
- Templates for predictability
- LLM for complex data
- Hybrid approach balances both

## Testing

### Unit Tests

Test the response formatter directly:

```bash
cd /home/nutanix/driva-main
python response_formatter.py
```

### Integration Tests

Test the full flow:

```bash
# Start the server
python main.py

# In another terminal, test various prompts
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"prompt":"list all recovery points"}'
```

## Troubleshooting

### Issue: Responses still showing raw JSON

**Solution:** Ensure response_formatter is initialized in main.py:
```bash
curl http://localhost:8000/health
# Check that "response_formatter": true
```

### Issue: LLM summarization taking too long

**Solution:** Adjust temperature and max_tokens in response_formatter.py:
```python
# Lower values for faster responses
temperature=0.2,
max_tokens=150
```

### Issue: Error messages not user-friendly

**Solution:** Check AI client connection and API keys. The formatter falls back to basic error messages if LLM is unavailable.

## Future Enhancements

1. **Caching** - Cache common summaries to reduce LLM calls
2. **Streaming** - Stream formatted responses for real-time feedback
3. **Localization** - Support multiple languages
4. **Custom Formats** - Allow users to choose response format (brief/detailed)
5. **Markdown Support** - Rich formatting for complex data

## Rollback

If you need to revert to raw JSON responses:

1. Comment out the response formatter call in main.py:
```python
# formatted_message = await response_formatter.format_response(...)
formatted_message = str(result.get("data"))  # Use raw data
```

2. Restore the `data` field in ChatResponse model:
```python
class ChatResponse(BaseModel):
    response: str
    action_type: str
    executed_endpoint: Optional[str] = None
    data: Optional[Dict[str, Any]] = None  # Add this back
    success: bool
```

## Support

For questions or issues:
- Check logs: `tail -f /path/to/app.log`
- Review health endpoint: `curl http://localhost:8000/health`
- Contact: @Vaibhav (Owner)

