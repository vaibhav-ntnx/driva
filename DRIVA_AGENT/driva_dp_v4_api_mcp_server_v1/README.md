# Nutanix Data Protection v4 API MCP Server

A Model Context Protocol (MCP) server that exposes Nutanix Data.
Protection v4 APIs as tools for AI assistants.

## Features

This MCP server provides comprehensive access to:

- **Recovery Points**: Create, list, restore, replicate, and manage.
  point-in-time snapshots.
- **Consistency Groups**: Manage crash-consistent snapshots of.
  multiple VMs and volume groups.
- **Protected Resources**: View protection status and restore.
  protected VMs/volumes.
- **Recovery Plan Jobs**: Track and manage disaster recovery.
  execution jobs.
- **Recycle Bin**: Manage and restore soft-deleted VMs and.
  volume groups.

## Installation

### Prerequisites

- Python 3.10 or higher.
- `uv` package manager (recommended).

### Install Dependencies

```bash
# Using uv (recommended).
uv sync

# Or using pip.
pip install "mcp[cli]>=1.17.0"
```

## Usage

### Running the Server

```bash
# Using uv.
uv run python main.py

# Or directly.
python main.py
```

### Installing in Claude Desktop

```bash
# From the project directory.
uv run mcp install main.py
```

### Testing with MCP Inspector

```bash
uv run mcp dev main.py
```

## Available Tools

### Recovery Points

- `list_recovery_points`: List all recovery points with filtering.
- `get_recovery_point`: Get details of a specific recovery point.
- `create_recovery_point`: Create manual snapshots of VMs/volumes.
- `restore_recovery_point`: Restore from a recovery point.
- `replicate_recovery_point`: Replicate to another site.
- `delete_recovery_point`: Delete a recovery point.
- `set_recovery_point_expiration`: Set expiration time.

### Consistency Groups

- `list_consistency_groups`: List all consistency groups.
- `get_consistency_group`: Get group details.
- `create_consistency_group`: Create new consistency group.
- `update_consistency_group`: Update group membership.
- `delete_consistency_group`: Delete a group.
- `migrate_consistency_group`: Migrate group to another site.

### Protected Resources

- `get_protected_resource`: Get protection status.
- `restore_protected_resource`: Restore to specific time.
- `promote_protected_resource`: Promote replica to primary.

### Recovery Plan Jobs

- `list_recovery_plan_jobs`: List all DR execution jobs.
- `get_recovery_plan_job`: Get job details.
- `list_recovery_plan_job_execution_steps`: List job steps.
- `list_recovery_plan_job_validation_errors`: List errors.
- `delete_recovery_plan_job`: Delete a job.

### Recycle Bin

- `list_recycle_bin_vms`: List deleted VMs.
- `get_recycle_bin_vm`: Get VM details.
- `retrieve_recycle_bin_vm`: Restore VM.
- `delete_recycle_bin_vm`: Permanently delete VM.
- `list_recycle_bin_volume_groups`: List deleted volume groups.
- `retrieve_recycle_bin_volume_group`: Restore volume group.

### Helper Tools

- `list_all_available_operations`: List all operations.
- `get_api_endpoint_info`: Get endpoint details.
- `get_common_patterns`: Get API usage patterns.

## Example Usage

### List Recovery Points

```python
# List first 10 recovery points created after 2024-01-01.
list_recovery_points(
    limit=10,
    filter_expr="creationTime gt 2024-01-01T00:00:00Z"
)
```

### Create Recovery Point

```python
# Create snapshot of two VMs.
create_recovery_point(
    name="manual-backup-2024",
    vm_ext_ids=[
        "550e8400-e29b-41d4-a716-446655440000",
        "550e8400-e29b-41d4-a716-446655440001"
    ]
)
```

### Restore from Recovery Point

```python
# Restore VMs to a cluster.
restore_recovery_point(
    recovery_point_ext_id="rp-uuid",
    cluster_ext_id="cluster-uuid",
    vm_recovery_point_restores=[
        {
            "vmRecoveryPointExtId": "vm-rp-uuid",
            "vmOverrideSpec": {
                "name": "restored-vm-1"
            }
        }
    ]
)
```

### Create Consistency Group

```python
# Create group with 2 VMs and 1 volume group.
create_consistency_group(
    name="app-tier-group",
    members=[
        {
            "entityExtId": "vm-uuid-1",
            "entityType": "VM"
        },
        {
            "entityExtId": "vm-uuid-2",
            "entityType": "VM"
        },
        {
            "entityExtId": "vg-uuid-1",
            "entityType": "VOLUME_GROUP"
        }
    ]
)
```

## API Patterns

### Pagination

All list operations support pagination:

```
?$page=1&$limit=50
```

- Default limit: 50.
- Maximum limit: 500.

### Filtering

Use OData v4 filter expressions:

```
$filter=name eq 'backup' and status eq 'ACTIVE'
$filter=creationTime gt 2024-01-01T00:00:00Z
```

### Async Operations

Many operations return `TaskReference`:

```json
{
  "extId": "task-uuid",
  "taskType": "operation-type"
}
```

Poll task status to track completion.

### Required Headers

- Mutations: `NTNX-Request-Id` (unique UUID).
- Updates: `NTNX-Request-Id` + `If-Match` (ETag).

### Rate Limits

- Small clusters: 2-10 requests/second.
- Large clusters: 10-20 requests/second.
- XLarge clusters: 20-80 requests/second.

## API Version

This server implements Nutanix Data Protection v4.0 APIs.

Base path: `/api/data-protection/v4.0/`

## Development

### Project Structure

```
driva_dp_v4_api_mcp_server_v1/
├── main.py              # MCP server implementation.
├── pyproject.toml       # Project configuration.
├── README.md            # This file.
├── API_GUIDE.md         # Detailed API guide.
└── dp_v4_api_mcp_server_spec.md  # Server specification.
```

### Adding New Tools

To add new API endpoints:

1. Define a new function with `@mcp.tool()` decorator.
2. Add comprehensive docstring with parameter descriptions.
3. Return JSON with API specification.

Example:

```python
@mcp.tool()
def my_new_operation(param: str) -> str:
    """
    Brief description of operation.
    
    Args:
        param: Parameter description.
    
    Returns:
        JSON with API request specification.
    """
    return json.dumps({
        "operation": "operationId",
        "method": "GET",
        "path": "/api/data-protection/v4.0/endpoint",
        "description": "Operation description."
    }, indent=2)
```

## Resources

- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [MCP Specification](https://spec.modelcontextprotocol.io)
- [Nutanix API Documentation](https://www.nutanix.dev)

## License

See project root for license information.

