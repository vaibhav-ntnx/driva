# DRIVA Agent Package

LangChain-based agent implementation for DRIVA with comprehensive
security framework.

## Structure

```
agent/
├── __init__.py              # Package initialization
├── prompts.py               # Agent prompts and templates
├── memory.py                # Conversation memory management
├── tools.py                 # LangChain tools for V4 APIs
├── langchain_agent.py      # Main LangChain agent
└── security/                # Security framework
    ├── __init__.py
    ├── policies.py          # Security policies
    ├── auth.py              # Authentication & authorization
    ├── encryption.py        # Data encryption
    ├── monitoring.py        # Monitoring & anomaly detection
    ├── validation.py        # Input validation
    ├── output_filter.py     # Output filtering
    ├── guardrails.py        # Behavioral guardrails
    ├── audit.py             # Audit logging
    └── emergency.py         # Emergency protocols
```

## Components

### Core Agent

- **`langchain_agent.py`**: Main agent using LangChain ReAct pattern
- **`tools.py`**: V4 API tools for LangChain
- **`memory.py`**: Conversation context management
- **`prompts.py`**: Agent prompts and system instructions

### Security Framework

Each security module provides specific protection:

1. **policies.py** - Security policies and rules
2. **auth.py** - Authentication & authorization (RBAC/ABAC)
3. **encryption.py** - Data encryption with key rotation
4. **monitoring.py** - Real-time monitoring & anomaly detection
5. **validation.py** - Input validation & sanitization
6. **output_filter.py** - Output filtering & verification
7. **guardrails.py** - Behavioral guardrails & human approval
8. **audit.py** - Cryptographically signed audit logs
9. **emergency.py** - Emergency protocols & privilege revocation

## Usage

### Basic Usage

```python
from langchain_agent import LangChainAgent

agent = LangChainAgent(
    together_ai_api_key="your-api-key",
    together_ai_model="meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo",
    v4_handler=v4_handler,
    mcp_server=mcp_server
)

result = await agent.process_query(
    user_query="List all recovery points",
    user_id="user123",
    session_id="session456"
)
```

### Security Usage

```python
# Authentication
from security.auth import access_control

has_perm = access_control.has_permission(
    user_id="user123",
    operation="create_recovery_point"
)

# Input validation
from security.validation import input_validator

sanitized = input_validator.sanitize(user_input)

# Output filtering
from security.output_filter import output_filter

filter_result = output_filter.filter_output(
    agent_response,
    context={"user_id": "user123"}
)

# Monitoring
from security.monitoring import anomaly_detector

anomalies = anomaly_detector.get_anomalies(severity="high")
```

## Security Features

✅ Authentication & Authorization
✅ Zero Trust Architecture
✅ Encryption (in-transit & at-rest)
✅ Real-time Monitoring
✅ Input Validation
✅ Output Filtering
✅ Behavioral Guardrails
✅ Audit Logging
✅ Emergency Protocols

## Configuration

See `SECURITY_ARCHITECTURE.md` for detailed security documentation.

## Testing

```bash
# Run tests
pytest tests/

# Check linting
flake8 .
```

