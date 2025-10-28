# Usage Examples

Practical examples for common data protection operations.

## Recovery Point Management

### Create Daily Backup

```python
# Create a recovery point for production VMs.
create_recovery_point(
    name="prod-daily-backup-2024-10-12",
    vm_ext_ids=[
        "550e8400-e29b-41d4-a716-446655440000",  # web-server-1.
        "550e8400-e29b-41d4-a716-446655440001",  # web-server-2.
        "550e8400-e29b-41d4-a716-446655440002"   # db-server.
    ],
    expiration_time="2024-11-12T00:00:00Z"  # 30-day retention.
)
```

### List Recent Backups

```python
# Find backups created in the last week.
list_recovery_points(
    limit=50,
    filter_expr=(
        "creationTime gt 2024-10-05T00:00:00Z and "
        "name co 'daily-backup'"
    )
)
```

### Restore VM from Backup

```python
# Restore web server with new name.
restore_recovery_point(
    recovery_point_ext_id="550e8400-e29b-41d4-a716-446655440100",
    cluster_ext_id="550e8400-e29b-41d4-a716-446655440200",
    vm_recovery_point_restores=[
        {
            "vmRecoveryPointExtId": (
                "550e8400-e29b-41d4-a716-446655440101"
            ),
            "vmOverrideSpec": {
                "name": "web-server-1-restored-20241012"
            }
        }
    ]
)
```

### Cross-Site Replication

```python
# Replicate critical backup to DR site.
replicate_recovery_point(
    recovery_point_ext_id="550e8400-e29b-41d4-a716-446655440100",
    pc_ext_id="550e8400-e29b-41d4-a716-446655440300",  # DR PC.
    cluster_ext_id="550e8400-e29b-41d4-a716-446655440400"  # DR.
)
```

## Consistency Group Operations

### Create Application Group

```python
# Group a 3-tier application for consistent backup.
create_consistency_group(
    name="ecommerce-app-tier",
    members=[
        # Web tier.
        {
            "entityExtId": "550e8400-e29b-41d4-a716-446655440000",
            "entityType": "VM"
        },
        {
            "entityExtId": "550e8400-e29b-41d4-a716-446655440001",
            "entityType": "VM"
        },
        # Application tier.
        {
            "entityExtId": "550e8400-e29b-41d4-a716-446655440002",
            "entityType": "VM"
        },
        {
            "entityExtId": "550e8400-e29b-41d4-a716-446655440003",
            "entityType": "VM"
        },
        # Database tier.
        {
            "entityExtId": "550e8400-e29b-41d4-a716-446655440004",
            "entityType": "VM"
        },
        # Shared storage.
        {
            "entityExtId": "550e8400-e29b-41d4-a716-446655440005",
            "entityType": "VOLUME_GROUP"
        }
    ]
)
```

### Update Group Membership

```python
# Add new VM to existing consistency group.
update_consistency_group(
    ext_id="550e8400-e29b-41d4-a716-446655440100",
    name="ecommerce-app-tier",
    members=[
        # Existing members + new VM.
        # ... (previous members).
        {
            "entityExtId": "550e8400-e29b-41d4-a716-446655440010",
            "entityType": "VM"
        }
    ],
    etag="etag-value-from-previous-get"
)
```

### Migrate Application Stack

```python
# Move entire application to new site.
migrate_consistency_group(
    ext_id="550e8400-e29b-41d4-a716-446655440100",
    target_pc_ext_id="550e8400-e29b-41d4-a716-446655440300",
    target_cluster_ext_id="550e8400-e29b-41d4-a716-446655440400"
)
```

## Protected Resource Management

### Check Protection Status

```python
# View replication status for critical VM.
get_protected_resource(
    ext_id="550e8400-e29b-41d4-a716-446655440000"
)

# Returns: protection status, replication states,.
# restorable time ranges, source/target sites.
```

### Restore to Point in Time

```python
# Restore VM to specific timestamp.
restore_protected_resource(
    ext_id="550e8400-e29b-41d4-a716-446655440000",
    cluster_ext_id="550e8400-e29b-41d4-a716-446655440200",
    restore_time="2024-10-12T08:00:00Z"  # 8 AM today.
)
```

### Failover Operation

```python
# Promote DR replica to primary after disaster.
promote_protected_resource(
    ext_id="550e8400-e29b-41d4-a716-446655440000"
)
```

## Recovery Plan Job Tracking

### Monitor Failover Progress

```python
# Get overall job status.
get_recovery_plan_job(
    ext_id="550e8400-e29b-41d4-a716-446655440100"
)

# Get detailed step information.
list_recovery_plan_job_execution_steps(
    recovery_plan_job_ext_id=(
        "550e8400-e29b-41d4-a716-446655440100"
    ),
    page=1,
    limit=50
)
```

### Check Validation Errors

```python
# View why validation failed.
list_recovery_plan_job_validation_errors(
    recovery_plan_job_ext_id=(
        "550e8400-e29b-41d4-a716-446655440100"
    )
)
```

### List Recent DR Tests

```python
# Find all DR test jobs from last month.
list_recovery_plan_jobs(
    page=1,
    limit=20
)
```

## Recycle Bin Operations

### View Deleted Resources

```python
# List recently deleted VMs.
list_recycle_bin_vms(page=1, limit=20)

# List deleted volume groups.
list_recycle_bin_volume_groups(page=1, limit=20)
```

### Restore Accidentally Deleted VM

```python
# Get VM details from recycle bin.
get_recycle_bin_vm(
    ext_id="550e8400-e29b-41d4-a716-446655440000"
)

# Restore the VM.
retrieve_recycle_bin_vm(
    ext_id="550e8400-e29b-41d4-a716-446655440000"
)
```

### Permanently Delete Old Resources

```python
# Free up storage by purging old deletion.
delete_recycle_bin_vm(
    ext_id="550e8400-e29b-41d4-a716-446655440000"
)
```

## Advanced Filtering Examples

### Filter by Date Range

```python
# Recovery points from specific month.
list_recovery_points(
    filter_expr=(
        "creationTime ge 2024-09-01T00:00:00Z and "
        "creationTime lt 2024-10-01T00:00:00Z"
    )
)
```

### Filter by Name Pattern

```python
# Find all backups containing "prod".
list_recovery_points(
    filter_expr="name co 'prod'"
)
```

### Multiple Conditions

```python
# Active production backups from last week.
list_recovery_points(
    filter_expr=(
        "status eq 'ACTIVE' and "
        "name co 'prod' and "
        "creationTime gt 2024-10-05T00:00:00Z"
    )
)
```

### Filter Consistency Groups

```python
# Find groups with specific owner.
list_consistency_groups(
    filter_expr=(
        "ownerExtId eq '550e8400-e29b-41d4-a716-446655440000'"
    )
)
```

## Pagination Examples

### Process All Pages

```python
# Pseudo-code for paginating through all results.
page = 1
limit = 50
has_more = True

while has_more:
    result = list_recovery_points(page=page, limit=limit)
    # Process result.items.
    
    if len(result.items) < limit:
        has_more = False
    else:
        page += 1
```

### Large Batch Processing

```python
# Get maximum items per page.
list_recovery_points(page=1, limit=500)  # Max limit.
```

## Expiration Management

### Set 30-Day Retention

```python
# Configure recovery point to expire in 30 days.
from datetime import datetime, timedelta

expiration = datetime.now() + timedelta(days=30)

set_recovery_point_expiration(
    recovery_point_ext_id=(
        "550e8400-e29b-41d4-a716-446655440100"
    ),
    expiration_time=expiration.isoformat(),
    etag="etag-from-get-operation"
)
```

### Set Long-Term Retention

```python
# Keep for 1 year.
from datetime import datetime, timedelta

expiration = datetime.now() + timedelta(days=365)

set_recovery_point_expiration(
    recovery_point_ext_id=(
        "550e8400-e29b-41d4-a716-446655440100"
    ),
    expiration_time=expiration.isoformat(),
    etag="etag-value"
)
```

## Helper Tool Usage

### Discover Available Operations

```python
# Get categorized list of all operations.
list_all_available_operations()

# Returns operations grouped by:
# - recovery_points.
# - consistency_groups.
# - protected_resources.
# - recovery_plan_jobs.
# - recycle_bin.
```

### Learn API Patterns

```python
# Get common patterns and best practices.
get_common_patterns()

# Returns:
# - Pagination defaults and limits.
# - Filtering syntax and operators.
# - Async operation handling.
# - Required headers.
# - Rate limits by cluster size.
```

### Get Endpoint Information

```python
# Learn about specific endpoint.
get_api_endpoint_info("listRecoveryPoints")

# Returns:
# - HTTP method.
# - Path.
# - Pagination support.
# - Rate limits.
# - Example filters.
```

## Error Handling Examples

### Handling Missing Resources

```python
# Try to get non-existent recovery point.
result = get_recovery_point(
    ext_id="00000000-0000-0000-0000-000000000000"
)

# Will indicate: ENTITY_NOT_FOUND error expected.
```

### Handling Invalid Parameters

```python
# Invalid UUID format.
result = get_recovery_point(ext_id="invalid-uuid")

# Will indicate: INVALID_ARGUMENT error expected.
```

### Handling Concurrent Updates

```python
# Update with wrong ETag.
result = update_consistency_group(
    ext_id="550e8400-e29b-41d4-a716-446655440100",
    name="updated-name",
    members=[...],
    etag="old-etag-value"
)

# Will indicate: CONFLICT error expected.
# Solution: Get fresh ETag and retry.
```

## Batch Operation Patterns

### Multiple VM Backup

```python
# Create recovery point for multiple VMs.
create_recovery_point(
    name="multi-vm-backup",
    vm_ext_ids=[
        f"550e8400-e29b-41d4-a716-44665544{i:04d}"
        for i in range(10)
    ]
)
```

### Restore Multiple VMs

```python
# Restore several VMs from same recovery point.
restore_recovery_point(
    recovery_point_ext_id="rp-uuid",
    cluster_ext_id="cluster-uuid",
    vm_recovery_point_restores=[
        {
            "vmRecoveryPointExtId": f"vm-rp-{i}",
            "vmOverrideSpec": {
                "name": f"restored-vm-{i}"
            }
        }
        for i in range(5)
    ]
)
```

## Production Workflows

### Daily Backup Workflow

```python
# 1. Create recovery point.
rp_result = create_recovery_point(
    name=f"daily-backup-{date.today()}",
    vm_ext_ids=production_vm_uuids
)

# 2. Wait for completion (poll task).
# task_id = rp_result.task_ext_id.

# 3. Replicate to DR site.
replicate_recovery_point(
    recovery_point_ext_id=rp_result.ext_id,
    pc_ext_id=dr_pc_uuid,
    cluster_ext_id=dr_cluster_uuid
)

# 4. Set expiration.
set_recovery_point_expiration(
    recovery_point_ext_id=rp_result.ext_id,
    expiration_time=thirty_days_from_now,
    etag=rp_result.etag
)
```

### DR Test Workflow

```python
# 1. Get protected resource status.
status = get_protected_resource(ext_id=vm_uuid)

# 2. Restore to test cluster.
restore_result = restore_protected_resource(
    ext_id=vm_uuid,
    cluster_ext_id=test_cluster_uuid,
    restore_time=latest_recovery_point
)

# 3. Monitor restoration.
# Poll task status.

# 4. Run application tests.
# (external to API).

# 5. Clean up test resources.
# Delete restored VMs.
```

## Tips and Best Practices

### 1. Use Descriptive Names

```python
# Good: Includes date, type, and purpose.
name="prod-ecommerce-daily-backup-2024-10-12"

# Bad: Generic name.
name="backup1"
```

### 2. Always Set Expiration

```python
# Prevent storage bloat.
create_recovery_point(
    name="backup",
    vm_ext_ids=[...],
    expiration_time="2024-11-12T00:00:00Z"
)
```

### 3. Use Consistency Groups for Apps

```python
# For multi-VM applications.
create_consistency_group(
    name="multi-tier-app",
    members=[...]  # All related VMs and volumes.
)
```

### 4. Filter Before Processing

```python
# Get only what you need.
list_recovery_points(
    limit=10,
    filter_expr="name co 'prod' and status eq 'ACTIVE'"
)
```

### 5. Handle Async Operations

```python
# Always wait for task completion.
result = create_recovery_point(...)
task_id = result.task_ext_id
# Poll /tasks/{task_id} until complete.
```

For more examples, see the [API_GUIDE.md](API_GUIDE.md).

