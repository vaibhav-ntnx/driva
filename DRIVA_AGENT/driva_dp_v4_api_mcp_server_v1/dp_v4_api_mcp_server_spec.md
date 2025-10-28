# Nutanix Data Protection v4 API MCP Server Specification

## Overview

This MCP server exposes Nutanix Data Protection v4 APIs as tools.
for AI assistants. It provides comprehensive access to recovery.
point management, disaster recovery, and data protection.
operations.

## Architecture

### Components

1. **MCP Server**: FastMCP-based server exposing tools.
2. **API Tools**: Functions representing individual API endpoints.
3. **Helper Tools**: Utilities for discovery and guidance.

### Data Flow

```
AI Assistant → MCP Client → MCP Server → API Specification.
                                      ↓.
                              Backend API (actual execution).
```

## API Modules

The server exposes tools from these API modules:

### 1. Config Module (`/config`)

Configuration and management of data protection entities.

**Endpoints:**
- Recovery Points: CRUD and lifecycle operations.
- Consistency Groups: Multi-entity crash-consistent snapshots.
- Protected Resources: Protection status and recovery.
- Recovery Plan Jobs: DR execution tracking.
- Recovery Config Stores: DR configuration backup to object.
  storage.
- Recycle Bin: Soft-deleted resource management.

### 2. Content Module (`/content`)

Access recovery point content and metadata.

**Endpoints:**
- Recovery Point Content: Browse and download disk data.
- VSS Operations: Windows VSS snapshot operations.

### 3. Operations Module (`/operations`)

Disaster recovery execution operations.

**Endpoints:**
- Recovery Plan Actions: Validate, failover, test, cleanup.

## Tool Categories

### Recovery Points

Manage point-in-time snapshots of VMs and volumes.

**Tools:**
- `list_recovery_points`: Paginated listing with filtering.
- `get_recovery_point`: Detailed information.
- `create_recovery_point`: Manual snapshot creation.
- `restore_recovery_point`: Restore to cluster.
- `replicate_recovery_point`: Cross-site replication.
- `delete_recovery_point`: Async deletion.
- `set_recovery_point_expiration`: Expiration management.

**Use Cases:**
- Create manual backups before maintenance.
- Restore VMs to previous state.
- Replicate critical data to DR site.
- Set retention policies.

### Consistency Groups

Group multiple entities for crash-consistent snapshots.

**Tools:**
- `list_consistency_groups`: List with pagination.
- `get_consistency_group`: Get details and membership.
- `create_consistency_group`: Create with 1-30 members.
- `update_consistency_group`: Modify membership.
- `delete_consistency_group`: Remove group.
- `migrate_consistency_group`: Cross-site migration.

**Use Cases:**
- Protect multi-tier applications together.
- Ensure data consistency across related VMs.
- Migrate application stacks between sites.

### Protected Resources

Track and manage protection status.

**Tools:**
- `get_protected_resource`: View protection details.
- `restore_protected_resource`: Point-in-time restore.
- `promote_protected_resource`: Promote replica to primary.

**Use Cases:**
- Check replication status.
- View restorable time ranges.
- Execute failover operations.

### Recovery Plan Jobs

Track disaster recovery execution.

**Tools:**
- `list_recovery_plan_jobs`: List execution history.
- `get_recovery_plan_job`: Job details and status.
- `list_recovery_plan_job_execution_steps`: Step-by-step.
  progress.
- `list_recovery_plan_job_validation_errors`: Pre-execution.
  checks.
- `delete_recovery_plan_job`: Clean up completed jobs.

**Use Cases:**
- Monitor failover progress.
- Debug validation failures.
- Audit DR test history.

### Recycle Bin

Manage soft-deleted resources.

**Tools:**
- `list_recycle_bin_vms`: List deleted VMs.
- `get_recycle_bin_vm`: VM details in recycle bin.
- `retrieve_recycle_bin_vm`: Restore deleted VM.
- `delete_recycle_bin_vm`: Permanently delete.
- `list_recycle_bin_volume_groups`: List deleted volumes.
- `retrieve_recycle_bin_volume_group`: Restore volume.

**Use Cases:**
- Recover accidentally deleted VMs.
- Free up storage by purging old deletions.
- Review deleted resources before permanent removal.

## API Patterns

### Pagination

All list operations support OData pagination:

```
?$page=1&$limit=50
```

- Default: 50 items per page.
- Maximum: 500 items per page.

### Filtering

OData v4 filter expressions:

```
$filter=name eq 'backup' and status eq 'ACTIVE'
$filter=creationTime gt 2024-01-01T00:00:00Z
```

**Operators**: `eq`, `ne`, `gt`, `lt`, `ge`, `le`, `and`, `or`.

### Async Operations

Operations that modify state return `TaskReference`:

```json
{
  "extId": "task-uuid",
  "taskType": "CREATE_RECOVERY_POINT"
}
```

Poll task status using the task UUID.

### UUID Format

All entity identifiers use RFC 4122 UUID format:

```
xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
```

### Required Headers

**Mutation Operations:**
- `NTNX-Request-Id`: Unique request ID (UUID) for.
  idempotency.

**Update Operations:**
- `NTNX-Request-Id`: Request ID.
- `If-Match`: ETag value for optimistic concurrency control.

### Rate Limits

Limits vary by cluster size:

| Cluster Size | Rate Limit |
|--------------|------------|
| XSmall       | 2-5 req/s  |
| Small        | 2-10 req/s |
| Large        | 10-20 req/s|
| XLarge       | 20-80 req/s|

## Tool Output Format

All tools return JSON with this structure:

```json
{
  "operation": "operationId",
  "method": "HTTP_METHOD",
  "path": "/api/data-protection/v4.0/endpoint",
  "query_params": {},
  "headers": {},
  "body": {},
  "description": "Human-readable description"
}
```

This provides the complete specification needed to execute the.
actual API call against a Nutanix backend.

## Helper Tools

### Discovery Tools

**`list_all_available_operations`**

Returns categorized list of all available operations by.
functional area.

**`get_api_endpoint_info`**

Get detailed information about a specific endpoint including.
rate limits, pagination support, and examples.

**`get_common_patterns`**

Returns common patterns for pagination, filtering, async.
operations, and header requirements.

## Error Handling

Standard error format:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human readable message",
    "details": []
  }
}
```

**Common Error Codes:**
- `ENTITY_NOT_FOUND`: Resource doesn't exist.
- `INVALID_ARGUMENT`: Invalid request parameters.
- `PERMISSION_DENIED`: Insufficient permissions.
- `CONFLICT`: Resource conflict (e.g., name collision).

## Best Practices

### 1. Use Pagination

Always paginate list operations to avoid overwhelming responses:

```python
list_recovery_points(page=1, limit=50)
```

### 2. Filter Efficiently

Use specific filters to reduce data transfer:

```python
filter_expr="creationTime gt 2024-01-01T00:00:00Z and status eq 'ACTIVE'"
```

### 3. Handle Async Operations

Poll task status with exponential backoff:
- Initial: 1 second.
- Max: 30 seconds.

### 4. Use Consistency Groups

For multi-VM applications, always use consistency groups to.
ensure crash-consistent snapshots.

### 5. Set Expiration Times

Configure expiration times to implement retention policies:

```python
set_recovery_point_expiration(
    recovery_point_ext_id="uuid",
    expiration_time="2024-12-31T23:59:59Z",
    etag="etag-value"
)
```

## OpenAPI Specifications

The server is based on OpenAPI v3 specifications located at:

```
ntnx-api-data-protection/
└── data-protection-api-definitions/
    └── defs/
        └── namespaces/
            └── data-protection/
                └── versioned/
                    └── v4/
                        └── modules/
                            ├── config/
                            ├── content/
                            └── operations/
```

Each module contains:
- `api/*.yaml`: Endpoint definitions.
- `models/*.yaml`: Schema definitions.
- `metadata/info.yaml`: Version information.

## API Version

**Current Version**: v4.0 (family 4, revision 3).

**Base Path**: `/api/data-protection/v4.0/`

**Supported Products:**
- Prism Central: 2024.3+.
- Prism Element: 6.8+.

## Security Considerations

### Authentication

The MCP server provides API specifications only. Actual.
authentication to Nutanix backends requires:

- Basic Auth.
- API Keys.
- OAuth 2.0 (for supported endpoints).

### Authorization

Operations require specific RBAC permissions:

- **Viewer roles**: Read-only operations.
- **Admin roles**: Full CRUD operations.
- **DR Admin**: Disaster recovery operations.

### Request ID Idempotency

Use the same `NTNX-Request-Id` to retry failed mutations.
safely. Backend will not duplicate operations.

## Monitoring and Observability

### Logging

The MCP server logs:
- Tool invocations.
- Parameter validation.
- Response generation.

### Metrics

Track:
- Tool call frequency.
- Common parameter patterns.
- Error rates.

## Extension Points

### Adding New Tools

1. Define function with `@mcp.tool()` decorator.
2. Add comprehensive docstring.
3. Implement parameter validation.
4. Return JSON specification.

### Custom Filtering

Extend filtering capabilities by:
1. Parsing OData expressions.
2. Validating filter syntax.
3. Providing filter examples.

### Batch Operations

Implement batch tools for:
- Bulk recovery point creation.
- Mass restore operations.
- Batch consistency group updates.

## References

- [MCP Protocol](https://modelcontextprotocol.io).
- [OpenAPI Specification](https://spec.openapis.org/oas/v3.0.0).
- [OData v4](https://www.odata.org/documentation/).
- [RFC 4122 UUID](https://tools.ietf.org/html/rfc4122).

## Version History

### v1.0.0 (2024-10-12)

- Initial release.
- 30+ tools covering main API operations.
- Support for recovery points, consistency groups, protected.
  resources.
- Recovery plan job tracking.
- Recycle bin management.
- Helper tools for discovery and guidance.
