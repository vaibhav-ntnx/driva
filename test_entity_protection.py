"""
Test script for Entity Protection Summary functionality
Tests the new VM, VG listing and protection summary features
Uses the protectionType field from entities to determine protection status
Owner: @Vaibhav
"""

import asyncio
import sys
from v4_endpoints_integration import V4EndpointsHandler
from mcp_server import MCPServer, MCPMessage, MCPMessageType
import warnings

# Suppress SSL warnings for self-signed certificates
warnings.filterwarnings('ignore', message='Unverified HTTPS request')


async def test_list_vms():
    """Test listing VMs"""
    print("\n" + "="*80)
    print("TEST 1: List VMs")
    print("="*80)
    
    handler = V4EndpointsHandler()
    
    try:
        # List first 10 VMs
        result = await handler.list_vms(limit=10)
        
        if result.get("success"):
            vms = result.get("data", {}).get("data", [])
            print(f"✓ Successfully retrieved {len(vms)} VMs")
            
            # Print first few VMs
            for i, vm in enumerate(vms[:3], 1):
                vm_id = vm.get("extId", "N/A")
                vm_name = vm.get("name", "Unknown")
                print(f"  {i}. {vm_name} (ID: {vm_id})")
            
            if len(vms) > 3:
                print(f"  ... and {len(vms) - 3} more")
        else:
            print(f"✗ Failed to list VMs: {result.get('error')}")
            print(f"  Message: {result.get('message', 'N/A')}")
            
    except Exception as e:
        print(f"✗ Error: {str(e)}")
    finally:
        await handler.close()
    
    print("="*80)


async def test_list_volume_groups():
    """Test listing Volume Groups"""
    print("\n" + "="*80)
    print("TEST 2: List Volume Groups")
    print("="*80)
    
    handler = V4EndpointsHandler()
    
    try:
        # List first 10 VGs
        result = await handler.list_volume_groups(limit=10)
        
        if result.get("success"):
            vgs = result.get("data", {}).get("data", [])
            print(f"✓ Successfully retrieved {len(vgs)} volume groups")
            
            # Print first few VGs
            for i, vg in enumerate(vgs[:3], 1):
                vg_id = vg.get("extId", "N/A")
                vg_name = vg.get("name", "Unknown")
                print(f"  {i}. {vg_name} (ID: {vg_id})")
            
            if len(vgs) > 3:
                print(f"  ... and {len(vgs) - 3} more")
        else:
            print(f"✗ Failed to list volume groups: {result.get('error')}")
            print(f"  Message: {result.get('message', 'N/A')}")
            
    except Exception as e:
        print(f"✗ Error: {str(e)}")
    finally:
        await handler.close()
    
    print("="*80)


async def test_entity_protection_summary():
    """Test getting entity protection summary"""
    print("\n" + "="*80)
    print("TEST 3: Entity Protection Summary")
    print("="*80)
    
    handler = V4EndpointsHandler()
    
    try:
        # Get protection summary (limit to 50 of each for testing)
        result = await handler.get_entity_protection_summary(
            vm_limit=50,
            vg_limit=50
        )
        
        if result.get("success"):
            summary = result.get("summary", {})
            
            print("✓ Successfully retrieved protection summary\n")
            
            # Print summary statistics
            print("SUMMARY STATISTICS:")
            print(f"  Total Entities:        {summary.get('total_entities', 0)}")
            print(f"    - VMs:               {summary.get('total_vms', 0)}")
            print(f"    - Volume Groups:     {summary.get('total_vgs', 0)}")
            print(f"\n  Protected Entities:    {summary.get('total_protected', 0)} ({summary.get('protection_percentage', 0)}%)")
            print(f"    - VMs:               {summary.get('protected_vms_count', 0)}")
            print(f"    - Volume Groups:     {summary.get('protected_vgs_count', 0)}")
            print(f"\n  Unprotected Entities:  {summary.get('total_unprotected', 0)}")
            print(f"    - VMs:               {summary.get('unprotected_vms_count', 0)}")
            print(f"    - Volume Groups:     {summary.get('unprotected_vgs_count', 0)}")
            
            # Print some protected entities
            protected_vms = result.get("protected_vms", [])
            if protected_vms:
                print(f"\nPROTECTED VMs (showing first 3):")
                for i, vm in enumerate(protected_vms[:3], 1):
                    protection_type = vm.get('protectionType', 'UNKNOWN')
                    print(f"  {i}. {vm.get('name')} (ID: {vm.get('extId')}, Type: {protection_type})")
                if len(protected_vms) > 3:
                    print(f"  ... and {len(protected_vms) - 3} more")
            
            # Print some unprotected entities
            unprotected_vms = result.get("unprotected_vms", [])
            if unprotected_vms:
                print(f"\nUNPROTECTED VMs (showing first 3):")
                for i, vm in enumerate(unprotected_vms[:3], 1):
                    protection_type = vm.get('protectionType', 'UNKNOWN')
                    print(f"  {i}. {vm.get('name')} (ID: {vm.get('extId')}, Type: {protection_type})")
                if len(unprotected_vms) > 3:
                    print(f"  ... and {len(unprotected_vms) - 3} more")
                    
            # Print some protected VGs
            protected_vgs = result.get("protected_vgs", [])
            if protected_vgs:
                print(f"\nPROTECTED Volume Groups (showing first 3):")
                for i, vg in enumerate(protected_vgs[:3], 1):
                    protection_type = vg.get('protectionType', 'UNKNOWN')
                    print(f"  {i}. {vg.get('name')} (ID: {vg.get('extId')}, Type: {protection_type})")
                if len(protected_vgs) > 3:
                    print(f"  ... and {len(protected_vgs) - 3} more")
            
            # Print recommendation
            if summary.get('total_unprotected', 0) > 0:
                print(f"\n⚠ RECOMMENDATION: {summary.get('total_unprotected', 0)} entities are not protected.")
                print("  Consider creating recovery points for unprotected entities.")
            else:
                print("\n✓ All entities are protected!")
                
        else:
            print(f"✗ Failed to get protection summary: {result.get('error')}")
            
    except Exception as e:
        print(f"✗ Error: {str(e)}")
    finally:
        await handler.close()
    
    print("="*80)


async def test_mcp_server_integration():
    """Test MCP Server integration with protection summary"""
    print("\n" + "="*80)
    print("TEST 4: MCP Server Integration")
    print("="*80)
    
    # Initialize handlers
    v4_handler = V4EndpointsHandler()
    mcp_server = MCPServer(v4_handler=v4_handler)
    
    try:
        # Create a session
        session_msg = MCPMessage(
            message_type=MCPMessageType.REQUEST.value,
            content={
                "action": "create_session",
                "user_id": "test_user"
            }
        )
        
        response = await mcp_server.process_message(session_msg)
        session_id = response.content.get("session_id")
        print(f"✓ Created session: {session_id}")
        
        # Test list VMs
        list_vms_msg = MCPMessage(
            message_type=MCPMessageType.REQUEST.value,
            content={
                "action": "list_vms",
                "parameters": {"limit": 5}
            },
            session_id=session_id
        )
        
        response = await mcp_server.process_message(list_vms_msg)
        if response.content.get("success"):
            vm_count = len(response.content.get("data", {}).get("data", []))
            print(f"✓ Listed VMs via MCP: {vm_count} VMs")
        else:
            print(f"✗ Failed to list VMs via MCP: {response.content.get('error')}")
        
        # Test protection summary via MCP
        protection_msg = MCPMessage(
            message_type=MCPMessageType.REQUEST.value,
            content={
                "action": "get_entity_protection_summary",
                "parameters": {"vm_limit": 20, "vg_limit": 20}
            },
            session_id=session_id
        )
        
        response = await mcp_server.process_message(protection_msg)
        if response.content.get("success"):
            summary = response.content.get("summary", {})
            print(f"✓ Got protection summary via MCP:")
            print(f"    Protected: {summary.get('total_protected', 0)}/{summary.get('total_entities', 0)} ({summary.get('protection_percentage', 0)}%)")
        else:
            print(f"✗ Failed to get protection summary via MCP: {response.content.get('error')}")
        
        # Get session stats
        stats = mcp_server.get_session_stats()
        print(f"\n✓ MCP Server Stats:")
        print(f"    Active sessions: {stats.get('active_sessions', 0)}")
        print(f"    Cached items: {stats.get('recovery_points_cached', 0)}")
        
    except Exception as e:
        print(f"✗ Error: {str(e)}")
    finally:
        await v4_handler.close()
    
    print("="*80)


async def run_all_tests():
    """Run all tests"""
    print("\n" + "#"*80)
    print("# ENTITY PROTECTION SUMMARY - TEST SUITE")
    print("#"*80)
    
    try:
        await test_list_vms()
        await test_list_volume_groups()
        await test_entity_protection_summary()
        await test_mcp_server_integration()
        
        print("\n" + "#"*80)
        print("# ALL TESTS COMPLETED")
        print("#"*80 + "\n")
        
    except Exception as e:
        print(f"\n✗ Test suite failed: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    print("""
    Entity Protection Summary Test Suite
    ====================================
    
    This script tests the new entity protection summary functionality.
    It will:
    1. List VMs from your Nutanix cluster
    2. List Volume Groups from your cluster
    3. Analyze protection status of all entities
    4. Test MCP server integration
    
    Make sure you have configured your environment variables:
    - V4_API_BASE_URL (default: https://localhost:9440/api/dataprotection/v4.0/config)
    - V4_USERNAME (default: admin)
    - V4_PASSWORD (default: Nutanix.123)
    
    Press Ctrl+C to cancel, or wait to begin tests...
    """)
    
    try:
        asyncio.run(run_all_tests())
    except KeyboardInterrupt:
        print("\n\nTests cancelled by user.")
        sys.exit(0)

