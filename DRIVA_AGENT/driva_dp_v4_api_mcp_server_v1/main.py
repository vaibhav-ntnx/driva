"""
Nutanix Data Protection v4 API MCP Server.

This MCP server exposes Nutanix Data Protection v4 APIs as tools.
It provides comprehensive access to recovery points, consistency.
groups, protected resources, and disaster recovery operations.
"""

import json
from typing import Any, Dict, List, Optional
from mcp.server.fastmcp import FastMCP

# Initialize the MCP server.
mcp = FastMCP(
    "Nutanix Data Protection v4 API",
    version="1.0.0"
)

# ============================================================.
# RECOVERY POINTS TOOLS.
# ============================================================.


@mcp.tool()
def list_recovery_points(
    page: Optional[int] = None,
    limit: Optional[int] = None,
    filter_expr: Optional[str] = None,
    cluster_id: Optional[str] = None
) -> str:
    """
    List recovery points with pagination and filtering.
    
    Recovery points are point-in-time snapshots of VMs/volumes.
    
    Args:
        page: Page number for pagination (default: 1).
        limit: Items per page, max 500 (default: 50).
        filter_expr: OData filter expression.
        cluster_id: Filter by cluster UUID.
    
    Returns:
        JSON with API request specification.
    """
    params = {}
    if page:
        params["$page"] = page
    if limit:
        params["$limit"] = limit
    if filter_expr:
        params["$filter"] = filter_expr
    
    headers = {}
    if cluster_id:
        headers["X-Cluster-Id"] = cluster_id
    
    return json.dumps({
        "operation": "listRecoveryPoints",
        "method": "GET",
        "path": "/api/data-protection/v4.0/recovery-points",
        "query_params": params,
        "headers": headers,
        "description": "List all recovery points with filtering."
    }, indent=2)


@mcp.tool()
def get_recovery_point(ext_id: str) -> str:
    """
    Get details of a specific recovery point by UUID.
    
    Args:
        ext_id: Recovery point UUID.
    
    Returns:
        JSON with API request specification.
    """
    return json.dumps({
        "operation": "getRecoveryPointById",
        "method": "GET",
        "path": f"/api/data-protection/v4.0/recovery-points/{ext_id}",
        "description": "Get recovery point details including VMs."
    }, indent=2)


@mcp.tool()
def create_recovery_point(
    name: str,
    vm_ext_ids: List[str],
    volume_group_ext_ids: Optional[List[str]] = None,
    expiration_time: Optional[str] = None
) -> str:
    """
    Create a manual recovery point for VMs and volume groups.
    
    Args:
        name: Recovery point name (max 80 chars).
        vm_ext_ids: List of VM UUIDs to snapshot.
        volume_group_ext_ids: List of volume group UUIDs.
        expiration_time: ISO 8601 timestamp for expiration.
    
    Returns:
        JSON with API request specification.
    """
    vm_recovery_points = [
        {"vmExtId": vm_id} for vm_id in vm_ext_ids
    ]
    
    body = {
        "name": name,
        "vmRecoveryPoints": vm_recovery_points
    }
    
    if volume_group_ext_ids:
        body["volumeGroupRecoveryPoints"] = [
            {"volumeGroupExtId": vg_id}
            for vg_id in volume_group_ext_ids
        ]
    
    if expiration_time:
        body["expirationTime"] = expiration_time
    
    return json.dumps({
        "operation": "createRecoveryPoint",
        "method": "POST",
        "path": "/api/data-protection/v4.0/recovery-points",
        "headers": {"NTNX-Request-Id": "uuid-required"},
        "body": body,
        "description": "Create manual recovery point."
    }, indent=2)


@mcp.tool()
def restore_recovery_point(
    recovery_point_ext_id: str,
    cluster_ext_id: str,
    vm_recovery_point_restores: Optional[List[Dict]] = None
) -> str:
    """
    Restore VMs and volumes from a recovery point.
    
    Args:
        recovery_point_ext_id: Recovery point UUID to restore.
        cluster_ext_id: Target cluster UUID.
        vm_recovery_point_restores: List of VM restore specs.
            Each should have vmRecoveryPointExtId and optional.
            vmOverrideSpec with new name.
    
    Returns:
        JSON with API request specification.
    """
    body = {
        "clusterExtId": cluster_ext_id
    }
    
    if vm_recovery_point_restores:
        body["vmRecoveryPointRestoreOverrides"] = (
            vm_recovery_point_restores
        )
    
    return json.dumps({
        "operation": "restoreRecoveryPoint",
        "method": "POST",
        "path": (
            f"/api/data-protection/v4.0/recovery-points/"
            f"{recovery_point_ext_id}/$actions/restore"
        ),
        "headers": {"NTNX-Request-Id": "uuid-required"},
        "body": body,
        "description": "Restore from recovery point to cluster."
    }, indent=2)


@mcp.tool()
def replicate_recovery_point(
    recovery_point_ext_id: str,
    pc_ext_id: str,
    cluster_ext_id: str
) -> str:
    """
    Replicate recovery point to another location.
    
    Args:
        recovery_point_ext_id: Recovery point UUID.
        pc_ext_id: Target Prism Central UUID.
        cluster_ext_id: Target cluster UUID.
    
    Returns:
        JSON with API request specification.
    """
    return json.dumps({
        "operation": "replicateRecoveryPoint",
        "method": "POST",
        "path": (
            f"/api/data-protection/v4.0/recovery-points/"
            f"{recovery_point_ext_id}/$actions/replicate"
        ),
        "headers": {"NTNX-Request-Id": "uuid-required"},
        "body": {
            "pcExtId": pc_ext_id,
            "clusterExtId": cluster_ext_id
        },
        "description": "Replicate recovery point to site."
    }, indent=2)


@mcp.tool()
def delete_recovery_point(recovery_point_ext_id: str) -> str:
    """
    Delete a recovery point.
    
    Args:
        recovery_point_ext_id: Recovery point UUID to delete.
    
    Returns:
        JSON with API request specification.
    """
    return json.dumps({
        "operation": "deleteRecoveryPointById",
        "method": "DELETE",
        "path": (
            f"/api/data-protection/v4.0/recovery-points/"
            f"{recovery_point_ext_id}"
        ),
        "headers": {"NTNX-Request-Id": "uuid-required"},
        "description": "Delete recovery point asynchronously."
    }, indent=2)


@mcp.tool()
def set_recovery_point_expiration(
    recovery_point_ext_id: str,
    expiration_time: str,
    etag: str
) -> str:
    """
    Set or update expiration time for a recovery point.
    
    Args:
        recovery_point_ext_id: Recovery point UUID.
        expiration_time: ISO 8601 timestamp.
        etag: ETag value for optimistic concurrency.
    
    Returns:
        JSON with API request specification.
    """
    return json.dumps({
        "operation": "setRecoveryPointExpirationTime",
        "method": "POST",
        "path": (
            f"/api/data-protection/v4.0/recovery-points/"
            f"{recovery_point_ext_id}/$actions/set-expiration-time"
        ),
        "headers": {
            "NTNX-Request-Id": "uuid-required",
            "If-Match": etag
        },
        "body": {"expirationTime": expiration_time},
        "description": "Update recovery point expiration time."
    }, indent=2)


# ============================================================.
# CONSISTENCY GROUPS TOOLS.
# ============================================================.


@mcp.tool()
def list_consistency_groups(
    page: Optional[int] = None,
    limit: Optional[int] = None,
    filter_expr: Optional[str] = None
) -> str:
    """
    List consistency groups with pagination.
    
    Consistency groups enable crash-consistent snapshots of.
    multiple VMs and volume groups together.
    
    Args:
        page: Page number (default: 1).
        limit: Items per page, max 500 (default: 50).
        filter_expr: OData filter expression.
    
    Returns:
        JSON with API request specification.
    """
    params = {}
    if page:
        params["$page"] = page
    if limit:
        params["$limit"] = limit
    if filter_expr:
        params["$filter"] = filter_expr
    
    return json.dumps({
        "operation": "listConsistencyGroups",
        "method": "GET",
        "path": "/api/data-protection/v4.0/consistency-groups",
        "query_params": params,
        "description": "List all consistency groups."
    }, indent=2)


@mcp.tool()
def get_consistency_group(ext_id: str) -> str:
    """
    Get details of a specific consistency group.
    
    Args:
        ext_id: Consistency group UUID.
    
    Returns:
        JSON with API request specification.
    """
    return json.dumps({
        "operation": "getConsistencyGroupById",
        "method": "GET",
        "path": (
            f"/api/data-protection/v4.0/consistency-groups/"
            f"{ext_id}"
        ),
        "description": "Get consistency group details."
    }, indent=2)


@mcp.tool()
def create_consistency_group(
    name: str,
    members: List[Dict[str, str]]
) -> str:
    """
    Create a consistency group with VMs and volume groups.
    
    Args:
        name: Group name (max 80 chars).
        members: List of members, each with entityExtId (UUID).
            and entityType (VM or VOLUME_GROUP). Min 1, max 30.
    
    Returns:
        JSON with API request specification.
    """
    return json.dumps({
        "operation": "createConsistencyGroup",
        "method": "POST",
        "path": "/api/data-protection/v4.0/consistency-groups",
        "headers": {"NTNX-Request-Id": "uuid-required"},
        "body": {
            "name": name,
            "members": members
        },
        "description": "Create consistency group."
    }, indent=2)


@mcp.tool()
def update_consistency_group(
    ext_id: str,
    name: str,
    members: List[Dict[str, str]],
    etag: str
) -> str:
    """
    Update consistency group membership.
    
    Args:
        ext_id: Consistency group UUID.
        name: Updated name.
        members: Updated member list.
        etag: ETag for optimistic concurrency.
    
    Returns:
        JSON with API request specification.
    """
    return json.dumps({
        "operation": "updateConsistencyGroupById",
        "method": "PUT",
        "path": (
            f"/api/data-protection/v4.0/consistency-groups/"
            f"{ext_id}"
        ),
        "headers": {"If-Match": etag},
        "body": {
            "name": name,
            "members": members
        },
        "description": "Update consistency group membership."
    }, indent=2)


@mcp.tool()
def delete_consistency_group(ext_id: str) -> str:
    """
    Delete a consistency group.
    
    Args:
        ext_id: Consistency group UUID.
    
    Returns:
        JSON with API request specification.
    """
    return json.dumps({
        "operation": "deleteConsistencyGroupById",
        "method": "DELETE",
        "path": (
            f"/api/data-protection/v4.0/consistency-groups/"
            f"{ext_id}"
        ),
        "description": "Delete consistency group."
    }, indent=2)


@mcp.tool()
def migrate_consistency_group(
    ext_id: str,
    target_pc_ext_id: str,
    target_cluster_ext_id: str
) -> str:
    """
    Migrate consistency group to another site.
    
    Args:
        ext_id: Consistency group UUID.
        target_pc_ext_id: Target Prism Central UUID.
        target_cluster_ext_id: Target cluster UUID.
    
    Returns:
        JSON with API request specification.
    """
    return json.dumps({
        "operation": "migrateConsistencyGroup",
        "method": "POST",
        "path": (
            f"/api/data-protection/v4.0/consistency-groups/"
            f"{ext_id}/$actions/migrate"
        ),
        "headers": {"NTNX-Request-Id": "uuid-required"},
        "body": {
            "targetPcExtId": target_pc_ext_id,
            "targetClusterExtId": target_cluster_ext_id
        },
        "description": "Migrate consistency group to new site."
    }, indent=2)


# ============================================================.
# PROTECTED RESOURCES TOOLS.
# ============================================================.


@mcp.tool()
def get_protected_resource(ext_id: str) -> str:
    """
    Get protection status of a VM or volume group.
    
    Shows replication status, recovery info, and site details.
    
    Args:
        ext_id: Protected resource UUID.
    
    Returns:
        JSON with API request specification.
    """
    return json.dumps({
        "operation": "getProtectedResourceById",
        "method": "GET",
        "path": (
            f"/api/data-protection/v4.0/protected-resources/"
            f"{ext_id}"
        ),
        "description": "Get protected resource status."
    }, indent=2)


@mcp.tool()
def restore_protected_resource(
    ext_id: str,
    cluster_ext_id: str,
    restore_time: Optional[str] = None
) -> str:
    """
    Restore protected resource to a specific time.
    
    Args:
        ext_id: Protected resource UUID.
        cluster_ext_id: Target cluster UUID.
        restore_time: ISO 8601 timestamp (optional, latest).
    
    Returns:
        JSON with API request specification.
    """
    body = {"clusterExtId": cluster_ext_id}
    if restore_time:
        body["restoreTime"] = restore_time
    
    return json.dumps({
        "operation": "restoreProtectedResource",
        "method": "POST",
        "path": (
            f"/api/data-protection/v4.0/protected-resources/"
            f"{ext_id}/$actions/restore"
        ),
        "headers": {"NTNX-Request-Id": "uuid-required"},
        "body": body,
        "description": "Restore protected resource."
    }, indent=2)


@mcp.tool()
def promote_protected_resource(ext_id: str) -> str:
    """
    Promote a replica to become the primary resource.
    
    Args:
        ext_id: Protected resource UUID.
    
    Returns:
        JSON with API request specification.
    """
    return json.dumps({
        "operation": "promoteProtectedResource",
        "method": "POST",
        "path": (
            f"/api/data-protection/v4.0/protected-resources/"
            f"{ext_id}/$actions/promote"
        ),
        "headers": {"NTNX-Request-Id": "uuid-required"},
        "description": "Promote replica to primary."
    }, indent=2)


# ============================================================.
# RECOVERY PLAN JOB TOOLS.
# ============================================================.


@mcp.tool()
def list_recovery_plan_jobs(
    page: Optional[int] = None,
    limit: Optional[int] = None
) -> str:
    """
    List recovery plan execution jobs.
    
    Shows failover, validation, and test execution history.
    
    Args:
        page: Page number (default: 1).
        limit: Items per page, max 500 (default: 50).
    
    Returns:
        JSON with API request specification.
    """
    params = {}
    if page:
        params["$page"] = page
    if limit:
        params["$limit"] = limit
    
    return json.dumps({
        "operation": "listRecoveryPlanJobs",
        "method": "GET",
        "path": "/api/data-protection/v4.0/recovery-plan-jobs",
        "query_params": params,
        "description": "List recovery plan execution jobs."
    }, indent=2)


@mcp.tool()
def get_recovery_plan_job(ext_id: str) -> str:
    """
    Get details of a recovery plan job execution.
    
    Args:
        ext_id: Recovery plan job UUID.
    
    Returns:
        JSON with API request specification.
    """
    return json.dumps({
        "operation": "getRecoveryPlanJobById",
        "method": "GET",
        "path": (
            f"/api/data-protection/v4.0/recovery-plan-jobs/"
            f"{ext_id}"
        ),
        "description": "Get recovery plan job details."
    }, indent=2)


@mcp.tool()
def list_recovery_plan_job_execution_steps(
    recovery_plan_job_ext_id: str,
    page: Optional[int] = None,
    limit: Optional[int] = None
) -> str:
    """
    List execution steps for a recovery plan job.
    
    Args:
        recovery_plan_job_ext_id: Recovery plan job UUID.
        page: Page number.
        limit: Items per page.
    
    Returns:
        JSON with API request specification.
    """
    params = {}
    if page:
        params["$page"] = page
    if limit:
        params["$limit"] = limit
    
    return json.dumps({
        "operation": "listExecutionStepsByRecoveryPlanJobId",
        "method": "GET",
        "path": (
            f"/api/data-protection/v4.0/recovery-plan-jobs/"
            f"{recovery_plan_job_ext_id}/execution-steps"
        ),
        "query_params": params,
        "description": "List job execution steps."
    }, indent=2)


@mcp.tool()
def list_recovery_plan_job_validation_errors(
    recovery_plan_job_ext_id: str,
    page: Optional[int] = None,
    limit: Optional[int] = None
) -> str:
    """
    List validation errors for a recovery plan job.
    
    Args:
        recovery_plan_job_ext_id: Recovery plan job UUID.
        page: Page number.
        limit: Items per page.
    
    Returns:
        JSON with API request specification.
    """
    params = {}
    if page:
        params["$page"] = page
    if limit:
        params["$limit"] = limit
    
    return json.dumps({
        "operation": "listValidationErrorsByRecoveryPlanJobId",
        "method": "GET",
        "path": (
            f"/api/data-protection/v4.0/recovery-plan-jobs/"
            f"{recovery_plan_job_ext_id}/validation-errors"
        ),
        "query_params": params,
        "description": "List validation errors for job."
    }, indent=2)


@mcp.tool()
def delete_recovery_plan_job(ext_id: str) -> str:
    """
    Delete a recovery plan job.
    
    Args:
        ext_id: Recovery plan job UUID.
    
    Returns:
        JSON with API request specification.
    """
    return json.dumps({
        "operation": "deleteRecoveryPlanJobById",
        "method": "DELETE",
        "path": (
            f"/api/data-protection/v4.0/recovery-plan-jobs/"
            f"{ext_id}"
        ),
        "headers": {"NTNX-Request-Id": "uuid-required"},
        "description": "Delete recovery plan job."
    }, indent=2)


# ============================================================.
# RECYCLE BIN TOOLS.
# ============================================================.


@mcp.tool()
def list_recycle_bin_vms(
    page: Optional[int] = None,
    limit: Optional[int] = None
) -> str:
    """
    List soft-deleted VMs in recycle bin.
    
    Args:
        page: Page number.
        limit: Items per page.
    
    Returns:
        JSON with API request specification.
    """
    params = {}
    if page:
        params["$page"] = page
    if limit:
        params["$limit"] = limit
    
    return json.dumps({
        "operation": "listRecycleBinVms",
        "method": "GET",
        "path": "/api/data-protection/v4.0/recycle-bin-vms",
        "query_params": params,
        "description": "List deleted VMs in recycle bin."
    }, indent=2)


@mcp.tool()
def get_recycle_bin_vm(ext_id: str) -> str:
    """
    Get details of a deleted VM in recycle bin.
    
    Args:
        ext_id: Recycle bin VM UUID.
    
    Returns:
        JSON with API request specification.
    """
    return json.dumps({
        "operation": "getRecycleBinVmById",
        "method": "GET",
        "path": (
            f"/api/data-protection/v4.0/recycle-bin-vms/{ext_id}"
        ),
        "description": "Get recycle bin VM details."
    }, indent=2)


@mcp.tool()
def retrieve_recycle_bin_vm(ext_id: str) -> str:
    """
    Restore a VM from recycle bin.
    
    Args:
        ext_id: Recycle bin VM UUID.
    
    Returns:
        JSON with API request specification.
    """
    return json.dumps({
        "operation": "retrieveRecycleBinVm",
        "method": "POST",
        "path": (
            f"/api/data-protection/v4.0/recycle-bin-vms/"
            f"{ext_id}/$actions/retrieve"
        ),
        "headers": {"NTNX-Request-Id": "uuid-required"},
        "description": "Restore VM from recycle bin."
    }, indent=2)


@mcp.tool()
def delete_recycle_bin_vm(ext_id: str) -> str:
    """
    Permanently delete a VM from recycle bin.
    
    Args:
        ext_id: Recycle bin VM UUID.
    
    Returns:
        JSON with API request specification.
    """
    return json.dumps({
        "operation": "deleteRecycleBinVmById",
        "method": "DELETE",
        "path": (
            f"/api/data-protection/v4.0/recycle-bin-vms/{ext_id}"
        ),
        "headers": {"NTNX-Request-Id": "uuid-required"},
        "description": "Permanently delete VM from recycle bin."
    }, indent=2)


@mcp.tool()
def list_recycle_bin_volume_groups(
    page: Optional[int] = None,
    limit: Optional[int] = None
) -> str:
    """
    List soft-deleted volume groups in recycle bin.
    
    Args:
        page: Page number.
        limit: Items per page.
    
    Returns:
        JSON with API request specification.
    """
    params = {}
    if page:
        params["$page"] = page
    if limit:
        params["$limit"] = limit
    
    return json.dumps({
        "operation": "listRecycleBinVolumeGroups",
        "method": "GET",
        "path": (
            "/api/data-protection/v4.0/recycle-bin-volume-groups"
        ),
        "query_params": params,
        "description": "List deleted volume groups in recycle bin."
    }, indent=2)


@mcp.tool()
def retrieve_recycle_bin_volume_group(ext_id: str) -> str:
    """
    Restore a volume group from recycle bin.
    
    Args:
        ext_id: Recycle bin volume group UUID.
    
    Returns:
        JSON with API request specification.
    """
    return json.dumps({
        "operation": "retrieveRecycleBinVolumeGroup",
        "method": "POST",
        "path": (
            f"/api/data-protection/v4.0/recycle-bin-volume-groups/"
            f"{ext_id}/$actions/retrieve"
        ),
        "headers": {"NTNX-Request-Id": "uuid-required"},
        "description": "Restore volume group from recycle bin."
    }, indent=2)


# ============================================================.
# HELPER TOOLS.
# ============================================================.


@mcp.tool()
def get_api_endpoint_info(operation_name: str) -> str:
    """
    Get detailed information about an API endpoint.
    
    Provides HTTP method, path, parameters, and examples.
    
    Args:
        operation_name: Name of the operation (e.g., listRP).
    
    Returns:
        JSON with endpoint information.
    """
    endpoints_info = {
        "listRecoveryPoints": {
            "method": "GET",
            "path": "/api/data-protection/v4.0/recovery-points",
            "pagination": True,
            "filtering": True,
            "rate_limit": "10 req/sec",
            "example_filter": (
                "creationTime gt 2024-01-01T00:00:00Z"
            )
        },
        "createRecoveryPoint": {
            "method": "POST",
            "path": "/api/data-protection/v4.0/recovery-points",
            "async": True,
            "returns": "TaskReference",
            "rate_limit": "2-3 req/sec"
        },
        "restoreRecoveryPoint": {
            "method": "POST",
            "path": "/recovery-points/{id}/$actions/restore",
            "async": True,
            "returns": "TaskReference",
            "rate_limit": "2 req/sec"
        }
    }
    
    info = endpoints_info.get(
        operation_name,
        {"error": "Operation not found"}
    )
    
    return json.dumps(info, indent=2)


@mcp.tool()
def list_all_available_operations() -> str:
    """
    List all available data protection operations.
    
    Returns categorized list of all API operations.
    
    Returns:
        JSON with categorized operations.
    """
    operations = {
        "recovery_points": [
            "list_recovery_points",
            "get_recovery_point",
            "create_recovery_point",
            "restore_recovery_point",
            "replicate_recovery_point",
            "delete_recovery_point",
            "set_recovery_point_expiration"
        ],
        "consistency_groups": [
            "list_consistency_groups",
            "get_consistency_group",
            "create_consistency_group",
            "update_consistency_group",
            "delete_consistency_group",
            "migrate_consistency_group"
        ],
        "protected_resources": [
            "get_protected_resource",
            "restore_protected_resource",
            "promote_protected_resource"
        ],
        "recovery_plan_jobs": [
            "list_recovery_plan_jobs",
            "get_recovery_plan_job",
            "list_recovery_plan_job_execution_steps",
            "list_recovery_plan_job_validation_errors",
            "delete_recovery_plan_job"
        ],
        "recycle_bin": [
            "list_recycle_bin_vms",
            "get_recycle_bin_vm",
            "retrieve_recycle_bin_vm",
            "delete_recycle_bin_vm",
            "list_recycle_bin_volume_groups",
            "retrieve_recycle_bin_volume_group"
        ]
    }
    
    return json.dumps(operations, indent=2)


@mcp.tool()
def get_common_patterns() -> str:
    """
    Get common patterns for using the Data Protection APIs.
    
    Provides guidance on pagination, filtering, async ops, etc.
    
    Returns:
        JSON with common patterns and best practices.
    """
    patterns = {
        "pagination": {
            "default_limit": 50,
            "max_limit": 500,
            "example": "?$page=1&$limit=50"
        },
        "filtering": {
            "syntax": "OData v4",
            "operators": ["eq", "ne", "gt", "lt", "ge", "le"],
            "example": "$filter=name eq 'backup' and status eq 'ACTIVE'"
        },
        "async_operations": {
            "returns": "TaskReference with extId",
            "polling": "Check task status with extId",
            "backoff": "1s initial, exponential to 30s"
        },
        "uuid_format": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "required_headers": {
            "mutations": ["NTNX-Request-Id"],
            "updates": ["NTNX-Request-Id", "If-Match"]
        },
        "rate_limits": {
            "small_cluster": "2-10 req/sec",
            "large_cluster": "10-20 req/sec",
            "xlarge_cluster": "20-80 req/sec"
        }
    }
    
    return json.dumps(patterns, indent=2)


def main():
    """Run the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
