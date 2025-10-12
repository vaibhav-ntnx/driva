# Recovery Points API - Quick Reference

## Quick Start

```python
from v4_endpoints_integration import V4EndpointsHandler

handler = V4EndpointsHandler()

# List recovery points
result = await handler.list_recovery_points(limit=10)

# Get specific recovery point
result = await handler.get_recovery_point_by_id("ext-id")

# Create recovery point
result = await handler.create_recovery_point(config_data)

# Delete recovery point
result = await handler.delete_recovery_point_by_id("ext-id")

# Restore from recovery point
result = await handler.restore_from_recovery_point("ext-id", restore_config)

# Replicate recovery point
result = await handler.replicate_recovery_point("ext-id", replication_config)

# Set expiration time
result = await handler.set_recovery_point_expiration_time("ext-id", expiration_config)

# Get VM recovery point
result = await handler.get_vm_recovery_point("rp-ext-id", "vm-rp-ext-id")

await handler.close()
```

## cURL Quick Commands

### List Recovery Points
```bash
curl -k -X GET "https://localhost:9440/api/dataprotection/v4.0/config/recovery-points?\$limit=10" \
  -H "Authorization: Basic YWRtaW46TnV0YW5peC4xMjM=" \
  -H "Accept: application/json"
```

### Get Recovery Point
```bash
curl -k -X GET "https://localhost:9440/api/dataprotection/v4.0/config/recovery-points/{ext-id}" \
  -H "Authorization: Basic YWRtaW46TnV0YW5peC4xMjM=" \
  -H "Accept: application/json"
```

### Delete Recovery Point
```bash
curl -k -X DELETE "https://localhost:9440/api/dataprotection/v4.0/config/recovery-points/{ext-id}" \
  -H "Authorization: Basic YWRtaW46TnV0YW5peC4xMjM=" \
  -H "Accept: application/json"
```

## Configuration

**.env file:**
```bash
V4_API_BASE_URL=https://localhost:9440/api/dataprotection/v4.0/config
V4_USERNAME=admin
V4_PASSWORD=Nutanix.123
```

## All Available Methods

| Method | Description | Returns Task ID |
|--------|-------------|-----------------|
| `list_recovery_points()` | List all recovery points | No |
| `get_recovery_point_by_id()` | Get specific recovery point | No |
| `create_recovery_point()` | Create new snapshot | Yes |
| `delete_recovery_point_by_id()` | Delete recovery point | Yes |
| `get_vm_recovery_point()` | Get VM recovery point details | No |
| `restore_from_recovery_point()` | Restore from snapshot | Yes |
| `replicate_recovery_point()` | Replicate to remote cluster | Yes |
| `set_recovery_point_expiration_time()` | Update expiration time | Yes |

## Query Parameters (list_recovery_points)

- `page`: Page number (0-based)
- `limit`: Items per page
- `filter`: OData filter (e.g., `"name eq 'snapshot1'"`)
- `orderby`: OData orderby (e.g., `"creationTime desc"`)
- `select`: OData select (e.g., `"name,extId"`)
- `cluster_id`: Filter by cluster

## Response Format

```python
{
    "success": True,
    "data": {...},
    "endpoint": "/recovery-points",
    "task_id": "uuid"  # Only for async operations
}
```

## Error Response

```python
{
    "success": False,
    "error": "HTTP 401",
    "message": "Unauthorized",
    "endpoint": "/recovery-points"
}
```

## Test Command

```bash
cd /home/nutanix/driva-main
source venv/bin/activate
python3 v4_endpoints_integration.py
```

---

**Full Documentation**: See `RECOVERY_POINTS_API.md`

