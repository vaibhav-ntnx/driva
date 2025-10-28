"""
Test script for the Data Protection v4 API MCP Server.

Run with: python test_server.py.
"""

import json


def test_tool_outputs():
    """Test that tool functions return valid JSON."""
    
    # Import the functions from main.
    from main import (
        list_recovery_points,
        create_recovery_point,
        restore_recovery_point,
        list_consistency_groups,
        create_consistency_group,
        get_protected_resource,
        list_all_available_operations,
        get_common_patterns
    )
    
    print("Testing MCP Server Tools...")
    print("=" * 60)
    
    # Test list_recovery_points.
    print("\n1. Testing list_recovery_points:")
    result = list_recovery_points(
        page=1,
        limit=10,
        filter_expr="status eq 'ACTIVE'"
    )
    data = json.loads(result)
    assert data["operation"] == "listRecoveryPoints"
    assert data["method"] == "GET"
    print("✓ list_recovery_points works correctly")
    
    # Test create_recovery_point.
    print("\n2. Testing create_recovery_point:")
    result = create_recovery_point(
        name="test-backup",
        vm_ext_ids=[
            "550e8400-e29b-41d4-a716-446655440000"
        ]
    )
    data = json.loads(result)
    assert data["operation"] == "createRecoveryPoint"
    assert data["method"] == "POST"
    assert "vmRecoveryPoints" in data["body"]
    print("✓ create_recovery_point works correctly")
    
    # Test restore_recovery_point.
    print("\n3. Testing restore_recovery_point:")
    result = restore_recovery_point(
        recovery_point_ext_id="rp-uuid",
        cluster_ext_id="cluster-uuid"
    )
    data = json.loads(result)
    assert data["operation"] == "restoreRecoveryPoint"
    assert "$actions/restore" in data["path"]
    print("✓ restore_recovery_point works correctly")
    
    # Test list_consistency_groups.
    print("\n4. Testing list_consistency_groups:")
    result = list_consistency_groups(page=1, limit=20)
    data = json.loads(result)
    assert data["operation"] == "listConsistencyGroups"
    print("✓ list_consistency_groups works correctly")
    
    # Test create_consistency_group.
    print("\n5. Testing create_consistency_group:")
    result = create_consistency_group(
        name="test-cg",
        members=[
            {
                "entityExtId": "vm-uuid",
                "entityType": "VM"
            }
        ]
    )
    data = json.loads(result)
    assert data["operation"] == "createConsistencyGroup"
    assert len(data["body"]["members"]) == 1
    print("✓ create_consistency_group works correctly")
    
    # Test get_protected_resource.
    print("\n6. Testing get_protected_resource:")
    result = get_protected_resource(ext_id="resource-uuid")
    data = json.loads(result)
    assert data["operation"] == "getProtectedResourceById"
    assert "resource-uuid" in data["path"]
    print("✓ get_protected_resource works correctly")
    
    # Test list_all_available_operations.
    print("\n7. Testing list_all_available_operations:")
    result = list_all_available_operations()
    data = json.loads(result)
    assert "recovery_points" in data
    assert "consistency_groups" in data
    assert "protected_resources" in data
    print("✓ list_all_available_operations works correctly")
    
    # Test get_common_patterns.
    print("\n8. Testing get_common_patterns:")
    result = get_common_patterns()
    data = json.loads(result)
    assert "pagination" in data
    assert "filtering" in data
    assert "async_operations" in data
    print("✓ get_common_patterns works correctly")
    
    print("\n" + "=" * 60)
    print("All tests passed! ✓")
    print("=" * 60)


if __name__ == "__main__":
    test_tool_outputs()

