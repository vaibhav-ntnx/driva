# Quickstart Guide

Get started with the Nutanix Data Protection v4 API MCP Server.
in 5 minutes.

## 1. Install Dependencies

```bash
cd driva/DRIVA_AGENT/driva_dp_v4_api_mcp_server_v1

# Install with uv (recommended).
uv sync

# Or with pip.
pip install "mcp[cli]>=1.17.0"
```

## 2. Test the Server

```bash
# Run the test suite.
python test_server.py
```

You should see:

```
Testing MCP Server Tools...
============================================================
1. Testing list_recovery_points:
✓ list_recovery_points works correctly
...
All tests passed! ✓
```

## 3. Try with MCP Inspector

```bash
# Start the interactive inspector.
uv run mcp dev main.py
```

This opens a web interface where you can:
- Browse all available tools.
- Test tool calls interactively.
- View request/response formats.

## 4. Install in Claude Desktop

```bash
# Auto-install configuration.
uv run mcp install main.py
```

Or manually add to Claude Desktop config:

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

**Windows**: `%APPDATA%/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "nutanix-data-protection": {
      "command": "uv",
      "args": [
        "--directory",
        "/path/to/driva_dp_v4_api_mcp_server_v1",
        "run",
        "python",
        "main.py"
      ]
    }
  }
}
```

Restart Claude Desktop to load the server.

## 5. Common Operations

### List Recovery Points

Ask Claude:

```
List the first 10 recovery points created after January 1, 2024.
```

### Create Recovery Point

Ask Claude:

```
Create a recovery point named "daily-backup" for VMs with.
UUIDs 550e8400-e29b-41d4-a716-446655440000 and.
550e8400-e29b-41d4-a716-446655440001.
```

### Create Consistency Group

Ask Claude:

```
Create a consistency group called "app-tier" containing:
- VM with UUID vm-uuid-1.
- VM with UUID vm-uuid-2.
- Volume group with UUID vg-uuid-1.
```

### Restore from Recovery Point

Ask Claude:

```
Restore recovery point rp-12345 to cluster cluster-67890,.
naming the restored VM as "restored-web-server".
```

## 6. Explore All Features

Ask Claude:

```
What data protection operations are available?
```

Or:

```
Show me common patterns for using the data protection APIs.
```

## Troubleshooting

### Server won't start

1. Check Python version: `python --version` (needs 3.10+).
2. Reinstall dependencies: `uv sync --force`.
3. Check for port conflicts.

### Claude Desktop doesn't see the server

1. Verify config file location.
2. Check full path in config is correct.
3. Restart Claude Desktop completely.
4. Check Claude Desktop logs.

### Tool calls return errors

1. Verify UUID format (xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx).
2. Check required headers are included.
3. Verify parameter types match documentation.

## Next Steps

- Read the [API Guide](API_GUIDE.md) for detailed endpoint.
  documentation.
- Review the [README](README.md) for complete feature list.
- Check the [OpenAPI specs](../../../../../../ntnx-api-data-protection/)
  for schema details.

## Getting Help

- Review tool descriptions: `list_all_available_operations`.
- Check API patterns: `get_common_patterns`.
- Get endpoint details: `get_api_endpoint_info("operationName")`.

Happy protecting! 🛡️

