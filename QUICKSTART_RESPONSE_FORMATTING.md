# Quick Start: Human-Readable Responses

## 🎯 What Changed?

**Before:** API returned raw JSON (nested objects, technical fields, hard to read)
**After:** API returns clean, human-readable messages

---

## ⚡ Quick Test (30 seconds)

### 1. Start the server
```bash
cd /home/nutanix/driva-main
source venv/bin/activate
python main.py
```

### 2. Test a restore operation
```bash
curl -s -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"prompt":"restore a313d080-6ebb-4549-bacd-59b89e90b45e"}' | jq
```

### 3. Expected Output
```json
{
  "response": "✓ Restore operation initiated successfully. Task ID: fb23653e-9e77-49cf-87b8-96f8de3022e2. You can track the progress using this task ID.",
  "action_type": "restore",
  "executed_endpoint": "/recovery-points/...",
  "success": true
}
```

**Clean and readable!** ✨

---

## 📋 Response Types

### Write Operations (Fast - No LLM)
```bash
# Restore
"✓ Restore operation initiated successfully. Task ID: abc-123. You can track the progress using this task ID."

# Create
"✓ Recovery point creation initiated successfully. Task ID: xyz-456. The snapshot is being created."

# Delete
"✓ Recovery point deletion initiated successfully. Task ID: def-789. The recovery point is being deleted."
```

### Read Operations (Natural Language - Uses LLM)
```bash
# List
"Found 5 recovery points. The most recent one (rp-001) was created at 10:30 AM for VM vm-123 on cluster cluster-456."

# Get Single
"Recovery Point Details:
- VM UUID: vm-uuid-123
- Created: 2024-10-13 10:30:00 UTC
- Cluster UUID: cluster-uuid-456"
```

### Error Messages (User-Friendly - Uses LLM)
```bash
"✗ The recovery point you're looking for doesn't exist. Please verify the ID and try again."
```

---

## 🔧 How It Works

```
User Prompt → AI Analysis → V4 API Call → Response Formatter → Human-Readable Message
                                                    ↑
                                                   LLM (for read/error only)
```

**Strategy:**
- **Write ops:** Templates (instant)
- **Read ops:** LLM summarization (1-2s)
- **Errors:** LLM processing (1-2s)

---

## 📂 Files Added

```
response_formatter.py              ← Core formatting logic
RESPONSE_FORMATTING.md             ← Full documentation
IMPLEMENTATION_SUMMARY.md          ← Technical details
CHANGES_SUMMARY.md                 ← What changed
QUICKSTART_RESPONSE_FORMATTING.md ← This file
test_response_formatting.py        ← Test suite
```

**Modified:**
```
main.py  ← Integrated response formatter
```

---

## ✅ Verify Installation

```bash
curl http://localhost:8000/health | jq '.components.response_formatter'
```

**Should return:** `true`

---

## 🧪 Run Tests

```bash
cd /home/nutanix/driva-main
source venv/bin/activate
python test_response_formatting.py
```

**Expected:** All tests pass with formatted examples

---

## 🎨 Customize

### Change a template message:
Edit `response_formatter.py`, line ~37:

```python
WRITE_TEMPLATES = {
    "restore_from_recovery_point": {
        "success": "Your custom message. Task ID: {task_id}.",
        ...
    }
}
```

### Adjust read summaries:
Edit `response_formatter.py`, line ~60:

```python
READ_SUMMARY_PROMPTS = {
    "list_recovery_points": """Your custom prompt..."""
}
```

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Still seeing raw JSON | Restart server, check health endpoint |
| "formatter is None" | Server not fully initialized, wait 5s |
| LLM calls failing | Check API keys: `echo $TOGETHER_AI_API_KEY` |
| Summaries inaccurate | Refine prompts in `response_formatter.py` |

---

## 📚 More Info

- **Full docs:** `RESPONSE_FORMATTING.md`
- **Technical details:** `IMPLEMENTATION_SUMMARY.md`
- **Changes:** `CHANGES_SUMMARY.md`

---

## 🚀 That's It!

Your API now returns clean, human-readable messages instead of raw JSON.

**Test it now:**
```bash
curl -s -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"prompt":"show all recovery points"}' | jq '.response'
```

Enjoy! 🎉

