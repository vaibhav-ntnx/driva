# Nutanix Data Protection v4 API Guide

This guide explains the Data Protection v4 APIs exposed through
the MCP server.

## API Modules

### 1. Config Module

Configuration and management of data protection entities.

#### Recovery Points
- **Purpose**: Manage point-in-time snapshots of VMs and volumes.
- **Key Operations**:
  - List/Get recovery points.
  - Create manual recovery points.
  - Delete recovery points.
  - Restore from recovery points.
  - Replicate to other locations.
  - Set expiration times.

#### Consistency Groups
- **Purpose**: Group multiple entities for crash-consistent backup.
- **Key Operations**:
  - List/Get consistency groups.
  - Create groups with VMs and volume groups.
  - Update membership.
  - Delete groups.
  - Migrate groups.

#### Protected Resources
- **Purpose**: Track protection status of entities.
- **Key Operations**:
  - View protection status.
  - See replication states.
  - Restore protected resources.
  - Promote replicas.

#### Recovery Plan Jobs
- **Purpose**: Track disaster recovery execution.
- **Key Operations**:
  - List/Get recovery plan jobs.
  - View execution steps.
  - View validation errors.
  - Delete jobs.

#### Recovery Config Stores
- **Purpose**: Store DR configurations in object storage.
- **Key Operations**:
  - Create/Update/Delete config stores.
  - List stored items.
  - Hydrate configurations.

#### Recycle Bin
- **Purpose**: Manage soft-deleted VMs and volume groups.
- **Key Operations**:
  - List deleted entities.
  - Retrieve from recycle bin.
  - Permanently delete.

### 2. Operations Module

Disaster recovery operations.

#### Recovery Plan Actions
- **Purpose**: Execute DR workflows.
- **Key Operations**:
  - Validate recovery plan.
  - Planned failover.
  - Unplanned failover.
  - Test failover.
  - Clean up resources.

### 3. Content Module

Access recovery point content and metadata.

#### Recovery Point Content
- **Purpose**: Browse and download recovery point data.
- **Key Operations**:
  - List disks in recovery point.
  - Get disk metadata.
  - Download disk content.

#### VSS Operations
- **Purpose**: Windows VSS snapshot operations.
- **Key Operations**:
  - List VSS writers.
  - Get VSS metadata.

## Common Patterns

### 1. List Operations

All list operations support pagination:

```json
{
  "$page": 1,
  "$limit": 50,
  "$filter": "OData filter expression"
}
```

### 2. UUID Parameters

Most operations use UUIDs for entity identification:
- Format: `xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx`.
- Called `extId` in request parameters.

### 3. Async Operations

Many operations return task references:

```json
{
  "extId": "task-uuid",
  "taskType": "operation-type"
}
```

Poll task status to track completion.

### 4. Request Headers

Required headers for mutations:
- `NTNX-Request-Id`: Unique request ID for idempotency.
- `If-Match`: ETag for optimistic concurrency (updates).

## Recovery Point Lifecycle

### 1. Create Recovery Point

```json
POST /recovery-points
{
  "name": "manual-snapshot-2024",
  "vmRecoveryPoints": [
    {
      "vmExtId": "vm-uuid-here"
    }
  ]
}
```

### 2. List Recovery Points

```json
GET /recovery-points?$limit=10&$filter=name eq 'manual'
```

### 3. Restore from Recovery Point

```json
POST /recovery-points/{extId}/$actions/restore
{
  "clusterExtId": "target-cluster-uuid",
  "vmRecoveryPointRestoreOverrides": [
    {
      "vmRecoveryPointExtId": "vm-rp-uuid",
      "vmOverrideSpec": {
        "name": "restored-vm"
      }
    }
  ]
}
```

### 4. Replicate Recovery Point

```json
POST /recovery-points/{extId}/$actions/replicate
{
  "pcExtId": "remote-pc-uuid",
  "clusterExtId": "remote-cluster-uuid"
}
```

### 5. Delete Recovery Point

```json
DELETE /recovery-points/{extId}
Headers:
  NTNX-Request-Id: unique-request-id
```

## Consistency Group Workflow

### 1. Create Consistency Group

```json
POST /consistency-groups
{
  "name": "app-tier-cg",
  "members": [
    {
      "entityExtId": "vm1-uuid",
      "entityType": "VM"
    },
    {
      "entityExtId": "vm2-uuid",
      "entityType": "VM"
    },
    {
      "entityExtId": "vg1-uuid",
      "entityType": "VOLUME_GROUP"
    }
  ]
}
```

### 2. Update Membership

```json
PUT /consistency-groups/{extId}
Headers:
  If-Match: etag-value
Body:
{
  "name": "app-tier-cg",
  "members": [
    // Updated member list.
  ]
}
```

### 3. Migrate Consistency Group

```json
POST /consistency-groups/{extId}/$actions/migrate
{
  "targetPcExtId": "target-pc-uuid",
  "targetClusterExtId": "target-cluster-uuid"
}
```

## Protected Resource Operations

### 1. View Protection Status

```json
GET /protected-resources/{extId}
```

Response includes:
- Source site reference.
- Site protection info.
- Replication states.
- Restorable time ranges.

### 2. Restore Protected Resource

```json
POST /protected-resources/{extId}/$actions/restore
{
  "clusterExtId": "target-cluster-uuid",
  "restoreTime": "2024-10-12T10:30:00Z"
}
```

## Recovery Plan Execution

### 1. Validate Recovery Plan

```json
POST /recovery-plans/{extId}/$actions/validate
{
  "validationType": "COMPLETE"
}
```

### 2. Execute Planned Failover

```json
POST /recovery-plans/{extId}/$actions/planned-failover
{
  "stageUuid": "stage-uuid",
  "executionParameters": {}
}
```

### 3. Execute Unplanned Failover

```json
POST /recovery-plans/{extId}/$actions/unplanned-failover
{
  "stageUuid": "stage-uuid",
  "recoveryPointExtId": "specific-rp-uuid"
}
```

### 4. Test Failover

```json
POST /recovery-plans/{extId}/$actions/test-failover
{
  "stageUuid": "stage-uuid"
}
```

### 5. Clean Up Test Resources

```json
POST /recovery-plans/{extId}/$actions/clean-up-resources
```

## Error Handling

All APIs follow standard error format:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human readable message",
    "details": []
  }
}
```

Common error codes:
- `ENTITY_NOT_FOUND`: Requested entity doesn't exist.
- `INVALID_ARGUMENT`: Invalid request parameters.
- `PERMISSION_DENIED`: Insufficient permissions.
- `CONFLICT`: Resource conflict (e.g., name collision).

## Best Practices

### 1. Pagination
Always use pagination for list operations:
- Default limit: 50.
- Maximum limit: 500.

### 2. Filtering
Use OData filters for efficient queries:
```
$filter=creationTime gt 2024-01-01T00:00:00Z and status eq 'ACTIVE'
```

### 3. Idempotency
Use `NTNX-Request-Id` header for mutation operations.

### 4. Polling
For async operations, poll task status:
- Initial delay: 1 second.
- Exponential backoff: 2x up to 30 seconds.

### 5. Concurrency
Use `If-Match` header with ETags for updates.

## Rate Limits

Rate limits vary by cluster size:
- Small clusters: 2-10 requests/second.
- Large clusters: 10-20 requests/second.
- XLarge clusters: 20-80 requests/second.

## API Versioning

Current version: v4.0.

All endpoints are prefixed with `/api/data-protection/v4.0/`.

## Further Reading

- OpenAPI Specifications: See YAML files in modules directory.
- MCP Server Documentation: See README.md.
- Recovery Points API: See RECOVERY_POINTS_API.md.

