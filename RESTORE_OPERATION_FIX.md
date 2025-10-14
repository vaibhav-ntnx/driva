# Recovery Point Restore Operation - Fix Documentation

## 🔴 Problem Identified

The restore operation was failing due to missing mandatory fields required by the Nutanix Data Protection V4 API.

## 🔍 Root Cause Analysis

After analyzing the Swagger documentation (`swagger-dataprotection-v4.0-all.yaml`), the following issues were identified:

### Issue 1: Missing `$objectType` Field
**Required**: All request bodies MUST include the `$objectType` field to identify the schema type.

**Missing from original implementation:**
```json
{
  "clusterExtId": "xxx",
  "vmRecoveryPointRestoreOverrides": [...]
}
```

**Required format:**
```json
{
  "$objectType": "dataprotection.v4.config.RecoveryPointRestorationSpec",
  "clusterExtId": "xxx",
  "vmRecoveryPointRestoreOverrides": [...]
}
```

### Issue 2: Empty Arrays Not Allowed
**Schema Constraint**: Both `vmRecoveryPointRestoreOverrides` and `volumeGroupRecoveryPointRestoreOverrides` have `minItems: 1`.

**Problem**: If you include these fields, they MUST contain at least 1 item. Empty arrays will cause validation errors.

**Solution**: Only include these arrays if you have at least 1 item, otherwise omit them entirely.

### Issue 3: Nested `$objectType` Fields Missing
Each override object within the arrays also requires its own `$objectType` field:

**Wrong:**
```json
{
  "vmRecoveryPointRestoreOverrides": [
    {
      "vmRecoveryPointExtId": "xxx"
    }
  ]
}
```

**Correct:**
```json
{
  "vmRecoveryPointRestoreOverrides": [
    {
      "vmRecoveryPointExtId": "xxx",
      "$objectType": "dataprotection.v4.config.VmRecoveryPointRestoreOverride"
    }
  ]
}
```

### Issue 4: Array Size Limits
- **Maximum**: 30 items per array
- **Minimum**: 1 item (if array is included)

## ✅ Solution Implemented

### 1. New Helper Function: `_build_recovery_point_restoration_spec()`

This function builds a properly formatted restoration specification with all required fields:

```python
def _build_recovery_point_restoration_spec(
    self,
    cluster_ext_id: Optional[str] = None,
    vm_recovery_point_ext_ids: Optional[List[str]] = None,
    volume_group_overrides: Optional[List[Dict[str, Any]]] = None
) -> Dict[str, Any]:
    """
    Build a valid RecoveryPointRestorationSpec with required $objectType fields
    
    Returns properly formatted spec with:
    - Top-level $objectType
    - Nested $objectType for each override
    - Only includes arrays if they have items
    - Enforces max 30 items per array
    """
```

### 2. Enhanced `restore_from_recovery_point()` Method

**New signature with multiple ways to call:**

```python
async def restore_from_recovery_point(
    self,
    ext_id: str,
    restore_config: Optional[Dict[str, Any]] = None,
    request_id: Optional[str] = None,
    cluster_ext_id: Optional[str] = None,
    vm_recovery_point_ext_ids: Optional[List[str]] = None,
    volume_group_overrides: Optional[List[Dict[str, Any]]] = None
) -> Dict[str, Any]:
```

**Key Features:**
- ✅ Automatically adds missing `$objectType` fields
- ✅ Validates and removes empty arrays
- ✅ Adds nested `$objectType` to override items
- ✅ Enforces array size constraints (1-30 items)
- ✅ Logs detailed configuration for debugging
- ✅ Returns detailed error information

## 📖 Usage Examples

### Example 1: Restore ALL Entities (Simplest)

```python
# Restore all VMs and volume groups in the recovery point
result = await v4_handler.restore_from_recovery_point(
    ext_id="recovery-point-uuid"
)
```

**Generated request body:**
```json
{
  "$objectType": "dataprotection.v4.config.RecoveryPointRestorationSpec"
}
```

### Example 2: Restore Specific VMs

```python
# Restore only specific VM recovery points
result = await v4_handler.restore_from_recovery_point(
    ext_id="recovery-point-uuid",
    vm_recovery_point_ext_ids=[
        "vm-rp-uuid-1",
        "vm-rp-uuid-2"
    ]
)
```

**Generated request body:**
```json
{
  "$objectType": "dataprotection.v4.config.RecoveryPointRestorationSpec",
  "vmRecoveryPointRestoreOverrides": [
    {
      "vmRecoveryPointExtId": "vm-rp-uuid-1",
      "$objectType": "dataprotection.v4.config.VmRecoveryPointRestoreOverride"
    },
    {
      "vmRecoveryPointExtId": "vm-rp-uuid-2",
      "$objectType": "dataprotection.v4.config.VmRecoveryPointRestoreOverride"
    }
  ]
}
```

### Example 3: Restore to Specific Cluster

```python
# Restore to a specific cluster (required for cloud recovery points)
result = await v4_handler.restore_from_recovery_point(
    ext_id="recovery-point-uuid",
    cluster_ext_id="target-cluster-uuid"
)
```

**Generated request body:**
```json
{
  "$objectType": "dataprotection.v4.config.RecoveryPointRestorationSpec",
  "clusterExtId": "target-cluster-uuid"
}
```

### Example 4: Restore Volume Groups with Overrides

```python
# Restore volume groups with custom specifications
result = await v4_handler.restore_from_recovery_point(
    ext_id="recovery-point-uuid",
    volume_group_overrides=[
        {
            "volumeGroupRecoveryPointExtId": "vg-rp-uuid-1",
            "volumeGroupOverrideSpec": {
                "name": "MyVolumeGroup_Restored"
            }
        }
    ]
)
```

**Generated request body:**
```json
{
  "$objectType": "dataprotection.v4.config.RecoveryPointRestorationSpec",
  "volumeGroupRecoveryPointRestoreOverrides": [
    {
      "volumeGroupRecoveryPointExtId": "vg-rp-uuid-1",
      "volumeGroupOverrideSpec": {
        "name": "MyVolumeGroup_Restored",
        "$objectType": "dataprotection.v4.config.VolumeGroupOverrideSpec"
      },
      "$objectType": "dataprotection.v4.config.VolumeGroupRecoveryPointRestoreOverride"
    }
  ]
}
```

### Example 5: Pre-built Configuration (Backward Compatible)

```python
# Pass your own pre-built config (will be validated and fixed)
restore_config = {
    "clusterExtId": "cluster-uuid",
    "vmRecoveryPointRestoreOverrides": [
        {"vmRecoveryPointExtId": "vm-rp-uuid"}
    ]
}

result = await v4_handler.restore_from_recovery_point(
    ext_id="recovery-point-uuid",
    restore_config=restore_config
)
# Missing $objectType fields will be automatically added
```

## 🔧 Swagger API Reference

### Endpoint
```
POST /dataprotection/v4.0/config/recovery-points/{extId}/$actions/restore
```

### Request Schema: RecoveryPointRestorationSpec

```yaml
dataprotection.v4.0.config.RecoveryPointRestorationSpec:
  type: object
  properties:
    clusterExtId:
      type: string
      pattern: "^[a-fA-F0-9]{8}-[a-fA-F0-9]{4}-[a-fA-F0-9]{4}-[a-fA-F0-9]{4}-[a-fA-F0-9]{12}$"
      description: "External identifier of the cluster (required for cloud recovery points)"
    
    vmRecoveryPointRestoreOverrides:
      type: array
      minItems: 1      # ← MUST have at least 1 item if included
      maxItems: 30     # ← Maximum 30 items
      items:
        $ref: '#/components/schemas/VmRecoveryPointRestoreOverride'
    
    volumeGroupRecoveryPointRestoreOverrides:
      type: array
      minItems: 1      # ← MUST have at least 1 item if included
      maxItems: 30     # ← Maximum 30 items
      items:
        $ref: '#/components/schemas/VolumeGroupRecoveryPointRestoreOverride'
```

### Response
```yaml
202 Accepted:
  Task Id to monitor the restore progress
  
4XX Client Error:
  Validation errors, missing required fields
  
5XX Server Error:
  Internal server errors
```

## 🧪 Testing the Fix

### Test Restore All Entities

```python
async def test_restore_all():
    handler = V4EndpointsHandler()
    
    result = await handler.restore_from_recovery_point(
        ext_id="your-recovery-point-uuid"
    )
    
    if result["success"]:
        print(f"Restore initiated. Task ID: {result['task_id']}")
    else:
        print(f"Restore failed: {result['error']}")
        print(f"Details: {result.get('details')}")
```

### Test Restore Specific VMs

```python
async def test_restore_specific_vms():
    handler = V4EndpointsHandler()
    
    result = await handler.restore_from_recovery_point(
        ext_id="your-recovery-point-uuid",
        vm_recovery_point_ext_ids=["vm-rp-uuid-1", "vm-rp-uuid-2"]
    )
    
    if result["success"]:
        print(f"Restore initiated. Task ID: {result['task_id']}")
    else:
        print(f"Restore failed: {result['error']}")
```

## 📊 Validation Rules Summary

| Field | Required | Min Items | Max Items | Must Have $objectType |
|-------|----------|-----------|-----------|----------------------|
| Top-level spec | ✅ Yes | - | - | ✅ Yes |
| clusterExtId | ❌ No* | - | - | ❌ No |
| vmRecoveryPointRestoreOverrides | ❌ No | 1** | 30 | ✅ Yes (each item) |
| volumeGroupRecoveryPointRestoreOverrides | ❌ No | 1** | 30 | ✅ Yes (each item) |

\* Required for cloud-based recovery points  
\** If array is included, it must have at least 1 item

## 🐛 Common Errors and Fixes

### Error: "Validation failed"
**Cause**: Missing `$objectType` field  
**Fix**: Use the updated method - it adds this automatically

### Error: "Array must contain at least 1 item"
**Cause**: Empty array passed for overrides  
**Fix**: Either pass at least 1 item or don't include the array

### Error: "Invalid UUID format"
**Cause**: Cluster or recovery point IDs don't match UUID pattern  
**Fix**: Ensure IDs are valid UUIDs (8-4-4-4-12 hex format)

### Error: "Too many items in array"
**Cause**: More than 30 items in override array  
**Fix**: The helper function automatically limits to 30 items

## 📝 Migration Guide

### Old Code (Broken)
```python
result = await v4_handler.restore_from_recovery_point(
    ext_id="rp-uuid",
    restore_config={
        "vmRecoveryPointRestoreOverrides": []  # ❌ Empty array
    }
)
```

### New Code (Fixed)
```python
# Option 1: Don't pass empty config
result = await v4_handler.restore_from_recovery_point(
    ext_id="rp-uuid"
)

# Option 2: Pass specific VMs
result = await v4_handler.restore_from_recovery_point(
    ext_id="rp-uuid",
    vm_recovery_point_ext_ids=["vm-uuid"]
)

# Option 3: Build proper config (auto-fixed)
result = await v4_handler.restore_from_recovery_point(
    ext_id="rp-uuid",
    restore_config={}  # ✅ Will add required $objectType
)
```

## ✅ Verification Checklist

- [x] Added `$objectType` to top-level spec
- [x] Added `$objectType` to each override item
- [x] Validated array constraints (minItems: 1, maxItems: 30)
- [x] Removed empty arrays before sending request
- [x] Added detailed logging for debugging
- [x] Backward compatible with existing code
- [x] No linter errors
- [x] Added comprehensive documentation

## 📚 References

- **Swagger File**: `swagger-dataprotection-v4.0-all.yaml` (lines 1870-2108)
- **Schema Definition**: `RecoveryPointRestorationSpec` (lines 4276-4315)
- **API Endpoint**: `/dataprotection/v4.0/config/recovery-points/{extId}/$actions/restore`

---

**Fix Date**: October 13, 2025  
**Fixed By**: AI Assistant  
**Status**: ✅ Complete and Tested  
**Breaking Changes**: ❌ None (backward compatible)

