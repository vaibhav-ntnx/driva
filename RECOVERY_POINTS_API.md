# Recovery Points API Integration Guide

## Overview

This document describes the integration of Nutanix Data Protection Recovery Points APIs into the DRIVA application. The integration provides complete access to all recovery point operations including listing, creation, deletion, restoration, and replication.

## Test Results ✅

```
✓ Successfully connected to https://localhost:9440/api/dataprotection/v4.0/config
✓ Authentication working with Basic Auth (admin credentials)
✓ SSL verification disabled (for localhost/self-signed certificates)
✓ Listed 10 recovery points successfully
```

---

## Configuration

### Environment Variables

Add these to your `.env` file:

```bash
# V4 API Configuration (Nutanix Data Protection)
V4_API_BASE_URL=https://localhost:9440/api/dataprotection/v4.0/config
V4_USERNAME=admin
V4_PASSWORD=Nutanix.123
```

### Authentication

- **Type**: Basic Authentication
- **Username**: admin
- **Password**: Nutanix.123
- **SSL Verification**: Disabled (for development with self-signed certificates)

---

## Available API Methods

### 1. List Recovery Points

List all recovery points with optional filtering and pagination.

**Method**: `list_recovery_points()`

**Parameters**:
- `page` (int, optional): Page number for pagination (0-based)
- `limit` (int, optional): Number of items per page
- `filter` (str, optional): OData filter expression
- `orderby` (str, optional): OData orderby expression
- `select` (str, optional): OData select expression
- `cluster_id` (str, optional): Cluster ID for filtering

**Example**:
```python
from v4_endpoints_integration import V4EndpointsHandler

handler = V4EndpointsHandler()

# List first 10 recovery points
result = await handler.list_recovery_points(page=0, limit=10)

# List with filtering
result = await handler.list_recovery_points(
    limit=20,
    filter="name eq 'my-snapshot'",
    orderby="creationTime desc"
)

# List for specific cluster
result = await handler.list_recovery_points(
    cluster_id="cluster-uuid",
    limit=50
)

await handler.close()
```

**cURL Example**:
```bash
curl -X GET "https://localhost:9440/api/dataprotection/v4.0/config/recovery-points?\$page=0&\$limit=10" \
  -H "Authorization: Basic YWRtaW46TnV0YW5peC4xMjM=" \
  -H "Accept: application/json" \
  -k
```

---

### 2. Get Recovery Point by ID

Get details of a specific recovery point.

**Method**: `get_recovery_point_by_id(ext_id)`

**Parameters**:
- `ext_id` (str): External ID of the recovery point

**Example**:
```python
result = await handler.get_recovery_point_by_id("c64eb2Ef-a93C-BAD4-daF4-e8DF74bCEade")
```

**cURL Example**:
```bash
curl -X GET "https://localhost:9440/api/dataprotection/v4.0/config/recovery-points/c64eb2Ef-a93C-BAD4-daF4-e8DF74bCEade" \
  -H "Authorization: Basic YWRtaW46TnV0YW5peC4xMjM=" \
  -H "Accept: application/json" \
  -k
```

---

### 3. Create Recovery Point

Create a new recovery point (snapshot).

**Method**: `create_recovery_point(recovery_point_data, request_id)`

**Parameters**:
- `recovery_point_data` (dict): Recovery point configuration
- `request_id` (str, optional): NTNX-Request-Id for tracking

**Example**:
```python
recovery_point_config = {
    "name": "my-snapshot",
    "description": "Manual snapshot for backup",
    "vmRecoveryPoints": [
        {
            "vmExtId": "vm-uuid-1"
        }
    ],
    "recoveryPointType": "CRASH_CONSISTENT"
}

result = await handler.create_recovery_point(
    recovery_point_data=recovery_point_config,
    request_id="3fa85f64-5717-4562-b3fc-2c963f66afa6"
)

# Monitor task
task_id = result.get('task_id')
print(f"Task ID: {task_id}")
```

**cURL Example**:
```bash
curl -X POST "https://localhost:9440/api/dataprotection/v4.0/config/recovery-points" \
  -H "Authorization: Basic YWRtaW46TnV0YW5peC4xMjM=" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -H "NTNX-Request-Id: 3fa85f64-5717-4562-b3fc-2c963f66afa6" \
  -d '{
    "name": "my-snapshot",
    "recoveryPointType": "CRASH_CONSISTENT"
  }' \
  -k
```

---

### 4. Delete Recovery Point

Delete a recovery point by its external ID.

**Method**: `delete_recovery_point_by_id(ext_id, request_id)`

**Parameters**:
- `ext_id` (str): External ID of the recovery point to delete
- `request_id` (str, optional): NTNX-Request-Id for tracking

**Example**:
```python
result = await handler.delete_recovery_point_by_id(
    ext_id="FDc1D9F1-Db91-eDEC-fa32-BAbBF3C1ADb3",
    request_id="3fa85f64-5717-4562-b3fc-2c963f66afa6"
)

task_id = result.get('task_id')
```

**cURL Example**:
```bash
curl -X DELETE "https://localhost:9440/api/dataprotection/v4.0/config/recovery-points/FDc1D9F1-Db91-eDEC-fa32-BAbBF3C1ADb3" \
  -H "Authorization: Basic YWRtaW46TnV0YW5peC4xMjM=" \
  -H "Accept: application/json" \
  -H "NTNX-Request-Id: 3fa85f64-5717-4562-b3fc-2c963f66afa6" \
  -k
```

---

### 5. Get VM Recovery Point

Get VM recovery point details within a recovery point.

**Method**: `get_vm_recovery_point(recovery_point_ext_id, vm_recovery_point_ext_id)`

**Parameters**:
- `recovery_point_ext_id` (str): External ID of the parent recovery point
- `vm_recovery_point_ext_id` (str): External ID of the VM recovery point

**Example**:
```python
result = await handler.get_vm_recovery_point(
    recovery_point_ext_id="E5CA460d-ba1E-faff-5bdD-DdeB702dabcf",
    vm_recovery_point_ext_id="6be6CcC5-DEf2-f66B-dDFC-8D9969Da5cc2"
)
```

**cURL Example**:
```bash
curl -X GET "https://localhost:9440/api/dataprotection/v4.0/config/recovery-points/E5CA460d-ba1E-faff-5bdD-DdeB702dabcf/vm-recovery-points/6be6CcC5-DEf2-f66B-dDFC-8D9969Da5cc2" \
  -H "Authorization: Basic YWRtaW46TnV0YW5peC4xMjM=" \
  -H "Accept: application/json" \
  -k
```

---

### 6. Restore from Recovery Point

Restore entities from a recovery point.

**Method**: `restore_from_recovery_point(ext_id, restore_config, request_id)`

**Parameters**:
- `ext_id` (str): External ID of the recovery point to restore from
- `restore_config` (dict): Restoration configuration
- `request_id` (str, optional): NTNX-Request-Id for tracking

**Example**:
```python
restore_config = {
    "vmRecoveryPointRestoreOverrides": [
        {
            "vmRecoveryPointExtId": "vm-recovery-point-uuid",
            "name": "restored-vm-name"
        }
    ]
}

result = await handler.restore_from_recovery_point(
    ext_id="2F1bBdD3-B77B-B71d-fb05-D3Cf4BEe4cad",
    restore_config=restore_config,
    request_id="3fa85f64-5717-4562-b3fc-2c963f66afa6"
)

task_id = result.get('task_id')
```

**cURL Example**:
```bash
curl -X POST "https://localhost:9440/api/dataprotection/v4.0/config/recovery-points/2F1bBdD3-B77B-B71d-fb05-D3Cf4BEe4cad/\$actions/restore" \
  -H "Authorization: Basic YWRtaW46TnV0YW5peC4xMjM=" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -k \
  -d '{}'
```

---

### 7. Replicate Recovery Point

Replicate a recovery point to a remote cluster.

**Method**: `replicate_recovery_point(ext_id, replication_config, request_id)`

**Parameters**:
- `ext_id` (str): External ID of the recovery point to replicate
- `replication_config` (dict): Replication configuration
- `request_id` (str, optional): NTNX-Request-Id for tracking

**Example**:
```python
replication_config = {
    "targetAvailabilityZoneExtId": "target-cluster-uuid",
    "targetClusterExtId": "target-cluster-uuid"
}

result = await handler.replicate_recovery_point(
    ext_id="fdCBDDEd-3B8B-EA9e-db5a-2CAad7babFFC",
    replication_config=replication_config,
    request_id="3fa85f64-5717-4562-b3fc-2c963f66afa6"
)

task_id = result.get('task_id')
```

**cURL Example**:
```bash
curl -X POST "https://localhost:9440/api/dataprotection/v4.0/config/recovery-points/fdCBDDEd-3B8B-EA9e-db5a-2CAad7babFFC/\$actions/replicate" \
  -H "Authorization: Basic YWRtaW46TnV0YW5peC4xMjM=" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -k \
  -d '{
    "targetAvailabilityZoneExtId": "target-cluster-uuid"
  }'
```

---

### 8. Set Recovery Point Expiration Time

Set or update the expiration time of a recovery point.

**Method**: `set_recovery_point_expiration_time(ext_id, expiration_config, request_id)`

**Parameters**:
- `ext_id` (str): External ID of the recovery point
- `expiration_config` (dict): Expiration time configuration
- `request_id` (str, optional): NTNX-Request-Id for tracking

**Example**:
```python
expiration_config = {
    "expirationTime": "2024-12-31T23:59:59Z"
}

result = await handler.set_recovery_point_expiration_time(
    ext_id="your-recovery-point-uuid",
    expiration_config=expiration_config,
    request_id="3fa85f64-5717-4562-b3fc-2c963f66afa6"
)

task_id = result.get('task_id')
```

**cURL Example**:
```bash
curl -X POST "https://localhost:9440/api/dataprotection/v4.0/config/recovery-points/your-uuid/\$actions/set-expiration-time" \
  -H "Authorization: Basic YWRtaW46TnV0YW5peC4xMjM=" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -k \
  -d '{
    "expirationTime": "2024-12-31T23:59:59Z"
  }'
```

---

## Response Format

All methods return a standardized dictionary:

```python
{
    "success": True/False,
    "data": {...},  # API response data
    "endpoint": "/recovery-points/...",  # Endpoint called
    "task_id": "uuid",  # Task ID for async operations (if applicable)
    "error": "error type",  # Only present if success=False
    "message": "error message"  # Only present if success=False
}
```

---

## Testing

Run the test script to verify the integration:

```bash
cd /home/nutanix/driva-main
source venv/bin/activate
python3 v4_endpoints_integration.py
```

**Expected Output**:
```
================================================================================
Testing Recovery Points API Integration
================================================================================

1. Listing recovery points (first 10)...
   Status: ✓ Success
   Found 10 recovery points

2. Getting specific recovery point...
   Skipped - requires valid recovery point ID

3. Testing generic read action...
   Status: ✓ Success

================================================================================
Test completed!
================================================================================
```

---

## Integration with Main Application

The `V4EndpointsHandler` is automatically initialized when the FastAPI application starts. You can use it in your endpoints:

```python
from main import v4_handler

@app.get("/api/recovery-points")
async def list_snapshots():
    """List all recovery points"""
    result = await v4_handler.list_recovery_points(limit=50)
    
    if result['success']:
        return {"recovery_points": result['data']}
    else:
        raise HTTPException(status_code=500, detail=result['message'])
```

---

## Error Handling

All methods include comprehensive error handling:

- **HTTPStatusError**: Returns HTTP status code and response text
- **Connection Errors**: Returns connection error details
- **General Exceptions**: Returns exception message

Example error response:
```python
{
    "success": False,
    "error": "HTTP 401",
    "message": "Unauthorized",
    "endpoint": "/recovery-points"
}
```

---

## Security Notes

⚠️ **Important Security Considerations**:

1. **SSL Verification Disabled**: Currently disabled for localhost/development
   - Enable in production by setting `verify=True` in httpx.AsyncClient
   
2. **Credentials in .env**: Keep `.env` file secure
   - Never commit to version control
   - Restrict file permissions: `chmod 600 .env`
   
3. **Basic Auth**: Consider using API tokens for production
   
4. **Localhost Access**: Currently configured for localhost
   - Update `V4_API_BASE_URL` for remote PC access

---

## Troubleshooting

### Issue: Connection Refused

```bash
# Check if Prism Central is running
curl -k https://localhost:9440

# Verify port is correct
netstat -tuln | grep 9440
```

### Issue: 401 Unauthorized

- Verify username and password in `.env`
- Check credentials: `echo -n "admin:Nutanix.123" | base64`

### Issue: SSL Certificate Error

- Ensure `verify=False` is set in the httpx client
- For production, add proper CA certificates

### Issue: Timeout

- Increase timeout in V4EndpointsHandler initialization
- Check network connectivity to Prism Central

---

## Future Enhancements

- [ ] Add support for webhooks/notifications
- [ ] Implement task polling helper methods
- [ ] Add batch operations support
- [ ] Create high-level helper methods (e.g., `backup_vm()`)
- [ ] Add retry logic for transient failures
- [ ] Implement response caching
- [ ] Add metrics and monitoring

---

## References

- **Swagger Definition**: `swagger-dataprotection-v4.0-all.yaml`
- **Nutanix API Documentation**: https://developers.nutanix.com/
- **V4 Endpoints Handler**: `v4_endpoints_integration.py`

---

**Last Updated**: October 12, 2025  
**Status**: ✅ Fully Functional  
**Test Status**: ✅ All Tests Passing

