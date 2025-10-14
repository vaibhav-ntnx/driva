"""
Test script for Response Formatting functionality
This script demonstrates the new human-readable response format
"""

import asyncio
import logging
from response_formatter import ResponseFormatter
from together_ai_integration import TogetherAIClient
from nai_integration import NAIClient
from config import get_settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_write_operations():
    """Test write operation formatting (template-based)"""
    print("\n" + "=" * 80)
    print("TEST 1: Write Operations (Template-Based Formatting)")
    print("=" * 80)
    
    settings = get_settings()
    
    # Initialize AI client based on configuration
    if settings.ai_provider.lower() == "nai":
        ai_client = NAIClient()
    else:
        ai_client = TogetherAIClient()
    
    formatter = ResponseFormatter(ai_client)
    
    # Test case 1: Successful restore operation
    print("\n1. Successful Restore Operation:")
    print("-" * 40)
    result = {
        "success": True,
        "data": {
            "data": {
                "extId": "ZXJnb24=:fb23653e-9e77-49cf-87b8-96f8de3022e2"
            }
        },
        "task_id": "ZXJnb24=:fb23653e-9e77-49cf-87b8-96f8de3022e2"
    }
    
    message = await formatter.format_response(
        action_type="restore",
        method_name="restore_from_recovery_point",
        result=result
    )
    print(f"Response: {message}")
    
    # Test case 2: Successful create operation
    print("\n2. Successful Create Recovery Point:")
    print("-" * 40)
    result = {
        "success": True,
        "task_id": "abc-123-def-456"
    }
    
    message = await formatter.format_response(
        action_type="write",
        method_name="create_recovery_point",
        result=result
    )
    print(f"Response: {message}")
    
    # Test case 3: Successful delete operation
    print("\n3. Successful Delete Operation:")
    print("-" * 40)
    result = {
        "success": True,
        "task_id": "delete-task-789"
    }
    
    message = await formatter.format_response(
        action_type="delete",
        method_name="delete_recovery_point_by_id",
        result=result
    )
    print(f"Response: {message}")
    
    await ai_client.close()


async def test_read_operations():
    """Test read operation formatting (LLM-based summarization)"""
    print("\n" + "=" * 80)
    print("TEST 2: Read Operations (LLM Summarization)")
    print("=" * 80)
    
    settings = get_settings()
    
    # Initialize AI client based on configuration
    if settings.ai_provider.lower() == "nai":
        ai_client = NAIClient()
    else:
        ai_client = TogetherAIClient()
    
    formatter = ResponseFormatter(ai_client)
    
    # Test case 1: List recovery points
    print("\n1. List Recovery Points:")
    print("-" * 40)
    result = {
        "success": True,
        "data": {
            "data": [
                {
                    "extId": "rp-001",
                    "creationTime": "2024-10-13T10:30:00Z",
                    "clusterExtId": "cluster-123",
                    "vmInfo": {
                        "extId": "vm-uuid-001"
                    }
                },
                {
                    "extId": "rp-002",
                    "creationTime": "2024-10-13T09:15:00Z",
                    "clusterExtId": "cluster-123",
                    "vmInfo": {
                        "extId": "vm-uuid-002"
                    }
                }
            ]
        }
    }
    
    message = await formatter.format_response(
        action_type="read",
        method_name="list_recovery_points",
        result=result
    )
    print(f"Response: {message}")
    
    # Test case 2: Get specific recovery point
    print("\n2. Get Specific Recovery Point:")
    print("-" * 40)
    result = {
        "success": True,
        "data": {
            "data": {
                "extId": "rp-001",
                "creationTime": "2024-10-13T10:30:00Z",
                "clusterExtId": "cluster-uuid-456",
                "vmInfo": {
                    "extId": "vm-uuid-123",
                    "name": "production-vm-01"
                },
                "sizeBytes": 53687091200
            }
        }
    }
    
    message = await formatter.format_response(
        action_type="read",
        method_name="get_recovery_point_by_id",
        result=result
    )
    print(f"Response: {message}")
    
    await ai_client.close()


async def test_error_operations():
    """Test error message formatting (LLM-based)"""
    print("\n" + "=" * 80)
    print("TEST 3: Error Operations (LLM-Processed Errors)")
    print("=" * 80)
    
    settings = get_settings()
    
    # Initialize AI client based on configuration
    if settings.ai_provider.lower() == "nai":
        ai_client = NAIClient()
    else:
        ai_client = TogetherAIClient()
    
    formatter = ResponseFormatter(ai_client)
    
    # Test case 1: Not found error
    print("\n1. Recovery Point Not Found:")
    print("-" * 40)
    result = {
        "success": False,
        "error": "HTTP 404",
        "message": "Recovery point not found",
        "details": "The requested recovery point with ID xyz-123 does not exist"
    }
    
    message = await formatter.format_response(
        action_type="read",
        method_name="get_recovery_point_by_id",
        result=result
    )
    print(f"Response: {message}")
    
    # Test case 2: Permission error
    print("\n2. Permission Error:")
    print("-" * 40)
    result = {
        "success": False,
        "error": "HTTP 403",
        "message": "Forbidden",
        "details": "User does not have permission to delete recovery points"
    }
    
    message = await formatter.format_response(
        action_type="delete",
        method_name="delete_recovery_point_by_id",
        result=result
    )
    print(f"Response: {message}")
    
    # Test case 3: Server error
    print("\n3. Server Error:")
    print("-" * 40)
    result = {
        "success": False,
        "error": "HTTP 500",
        "message": "Internal Server Error",
        "details": "An unexpected error occurred while processing the restore operation"
    }
    
    message = await formatter.format_response(
        action_type="restore",
        method_name="restore_from_recovery_point",
        result=result
    )
    print(f"Response: {message}")
    
    await ai_client.close()


async def main():
    """Run all tests"""
    print("\n" + "=" * 80)
    print("RESPONSE FORMATTING TEST SUITE")
    print("=" * 80)
    
    try:
        # Test write operations (fast, template-based)
        await test_write_operations()
        
        # Test read operations (LLM summarization)
        await test_read_operations()
        
        # Test error operations (LLM-processed errors)
        await test_error_operations()
        
        print("\n" + "=" * 80)
        print("ALL TESTS COMPLETED")
        print("=" * 80)
        
    except Exception as e:
        logger.error(f"Test failed: {str(e)}", exc_info=True)
        print(f"\n✗ Test suite failed: {str(e)}")


if __name__ == "__main__":
    # Suppress SSL warnings for self-signed certificates
    import warnings
    warnings.filterwarnings('ignore', message='Unverified HTTPS request')
    
    asyncio.run(main())

