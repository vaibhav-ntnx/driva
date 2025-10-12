"""
V4 Endpoints Integration Module
Handles integration with existing V4 API endpoints
Includes Recovery Points API integration for Nutanix Data Protection
Owner: @Vaibhav
"""

import os
import logging
from typing import Dict, Any, Optional, List
import httpx
from dotenv import load_dotenv
import base64

load_dotenv()
logger = logging.getLogger(__name__)


class V4EndpointsHandler:
    """Handler for V4 API endpoints integration"""
    
    def __init__(self):
        """Initialize V4 endpoints handler"""
        self.base_url = os.getenv("V4_API_BASE_URL", "https://localhost:9440/api/dataprotection/v4.0/config")
        self.username = os.getenv("V4_USERNAME", "admin")
        self.password = os.getenv("V4_PASSWORD", "Nutanix.123")
        
        # Create Basic Auth header
        credentials = f"{self.username}:{self.password}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Authorization": f"Basic {encoded_credentials}"
        }
        
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            headers=headers,
            timeout=60.0,
            verify=False  # Disable SSL certificate verification
        )
        
        logger.info(f"V4 Endpoints handler initialized with base URL: {self.base_url}")
    
    async def execute_read_action(
        self,
        endpoint: str,
        parameters: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Execute a read-only action using GET endpoint
        
        Args:
            endpoint: The V4 endpoint path (e.g., "/users", "/data")
            parameters: Query parameters for the request
            
        Returns:
            Dictionary containing the response data
        """
        try:
            logger.info(f"Executing READ action on endpoint: {endpoint}")
            
            response = await self.client.get(endpoint, params=parameters)
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Successfully retrieved data from {endpoint}")
            
            return {
                "success": True,
                "data": data,
                "endpoint": endpoint
            }
            
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error on READ action: {e.response.status_code} - {e.response.text}")
            return {
                "success": False,
                "error": f"HTTP {e.response.status_code}",
                "message": e.response.text,
                "endpoint": endpoint
            }
        except Exception as e:
            logger.error(f"Error executing READ action: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "endpoint": endpoint
            }
    
    async def execute_write_action(
        self,
        endpoint: str,
        data: Dict[str, Any],
        method: str = "POST"
    ) -> Dict[str, Any]:
        """
        Execute a write action using POST/PUT/PATCH endpoint
        
        Args:
            endpoint: The V4 endpoint path
            data: Data to send in the request body
            method: HTTP method (POST, PUT, PATCH)
            
        Returns:
            Dictionary containing the response data
        """
        try:
            logger.info(f"Executing WRITE action ({method}) on endpoint: {endpoint}")
            
            if method.upper() == "POST":
                response = await self.client.post(endpoint, json=data)
            elif method.upper() == "PUT":
                response = await self.client.put(endpoint, json=data)
            elif method.upper() == "PATCH":
                response = await self.client.patch(endpoint, json=data)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            
            result = response.json()
            logger.info(f"Successfully executed WRITE action on {endpoint}")
            
            return {
                "success": True,
                "data": result,
                "endpoint": endpoint,
                "method": method
            }
            
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error on WRITE action: {e.response.status_code} - {e.response.text}")
            return {
                "success": False,
                "error": f"HTTP {e.response.status_code}",
                "message": e.response.text,
                "endpoint": endpoint
            }
        except Exception as e:
            logger.error(f"Error executing WRITE action: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "endpoint": endpoint
            }
    
    async def execute_delete_action(
        self,
        endpoint: str,
        parameters: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Execute a delete action using DELETE endpoint
        
        Args:
            endpoint: The V4 endpoint path
            parameters: Query parameters for the request
            
        Returns:
            Dictionary containing the response data
        """
        try:
            logger.info(f"Executing DELETE action on endpoint: {endpoint}")
            
            response = await self.client.delete(endpoint, params=parameters)
            response.raise_for_status()
            
            result = response.json() if response.content else {}
            logger.info(f"Successfully executed DELETE action on {endpoint}")
            
            return {
                "success": True,
                "data": result,
                "endpoint": endpoint
            }
            
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error on DELETE action: {e.response.status_code} - {e.response.text}")
            return {
                "success": False,
                "error": f"HTTP {e.response.status_code}",
                "message": e.response.text,
                "endpoint": endpoint
            }
        except Exception as e:
            logger.error(f"Error executing DELETE action: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "endpoint": endpoint
            }
    
    async def get_available_endpoints(self) -> List[Dict[str, Any]]:
        """
        Get list of available V4 endpoints
        
        Returns:
            List of available endpoints with their metadata
        """
        # TODO: Implement endpoint discovery mechanism
        # This could query a /docs or /openapi.json endpoint
        logger.info("Fetching available V4 endpoints")
        
        # Placeholder - replace with actual endpoint discovery
        return [
            {"path": "/users", "method": "GET", "description": "Get users"},
            {"path": "/users", "method": "POST", "description": "Create user"},
            {"path": "/data", "method": "GET", "description": "Get data"},
            {"path": "/data", "method": "POST", "description": "Create data"},
        ]
    
    # ==================== RECOVERY POINTS API METHODS ====================
    
    async def list_recovery_points(
        self,
        page: Optional[int] = None,
        limit: Optional[int] = None,
        filter: Optional[str] = None,
        orderby: Optional[str] = None,
        select: Optional[str] = None,
        cluster_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        List all recovery points with optional filtering and pagination
        
        Args:
            page: Page number for pagination (0-based)
            limit: Number of items per page
            filter: OData filter expression
            orderby: OData orderby expression
            select: OData select expression
            cluster_id: Cluster ID for filtering (X-Cluster-Id header)
            
        Returns:
            Dictionary containing list of recovery points
        """
        try:
            logger.info("Listing recovery points")
            
            params = {}
            if page is not None:
                params["$page"] = page
            if limit is not None:
                params["$limit"] = limit
            if filter:
                params["$filter"] = filter
            if orderby:
                params["$orderby"] = orderby
            if select:
                params["$select"] = select
            
            headers = {}
            if cluster_id:
                headers["X-Cluster-Id"] = cluster_id
            
            response = await self.client.get("/recovery-points", params=params, headers=headers)
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Successfully retrieved {len(data.get('data', []))} recovery points")
            
            return {
                "success": True,
                "data": data,
                "endpoint": "/recovery-points"
            }
            
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error listing recovery points: {e.response.status_code} - {e.response.text}")
            return {
                "success": False,
                "error": f"HTTP {e.response.status_code}",
                "message": e.response.text,
                "endpoint": "/recovery-points"
            }
        except Exception as e:
            logger.error(f"Error listing recovery points: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "endpoint": "/recovery-points"
            }
    
    async def get_recovery_point_by_id(self, ext_id: str) -> Dict[str, Any]:
        """
        Get a specific recovery point by its external ID
        
        Args:
            ext_id: External ID of the recovery point
            
        Returns:
            Dictionary containing recovery point details
        """
        try:
            logger.info(f"Getting recovery point: {ext_id}")
            
            response = await self.client.get(f"/recovery-points/{ext_id}")
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Successfully retrieved recovery point: {ext_id}")
            
            return {
                "success": True,
                "data": data,
                "endpoint": f"/recovery-points/{ext_id}"
            }
            
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error getting recovery point: {e.response.status_code} - {e.response.text}")
            return {
                "success": False,
                "error": f"HTTP {e.response.status_code}",
                "message": e.response.text,
                "endpoint": f"/recovery-points/{ext_id}"
            }
        except Exception as e:
            logger.error(f"Error getting recovery point: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "endpoint": f"/recovery-points/{ext_id}"
            }
    
    async def create_recovery_point(
        self,
        recovery_point_data: Dict[str, Any],
        request_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create a new recovery point (snapshot)
        
        Args:
            recovery_point_data: Recovery point configuration data
            request_id: Optional NTNX-Request-Id for tracking
            
        Returns:
            Dictionary containing task ID to monitor the creation progress
        """
        try:
            logger.info("Creating recovery point")
            
            headers = {}
            if request_id:
                headers["NTNX-Request-Id"] = request_id
            
            response = await self.client.post("/recovery-points", json=recovery_point_data, headers=headers)
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Recovery point creation initiated. Task ID: {data.get('data', {}).get('extId')}")
            
            return {
                "success": True,
                "data": data,
                "endpoint": "/recovery-points",
                "task_id": data.get("data", {}).get("extId")
            }
            
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error creating recovery point: {e.response.status_code} - {e.response.text}")
            return {
                "success": False,
                "error": f"HTTP {e.response.status_code}",
                "message": e.response.text,
                "endpoint": "/recovery-points"
            }
        except Exception as e:
            logger.error(f"Error creating recovery point: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "endpoint": "/recovery-points"
            }
    
    async def delete_recovery_point_by_id(
        self,
        ext_id: str,
        request_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Delete a recovery point by its external ID
        
        Args:
            ext_id: External ID of the recovery point to delete
            request_id: Optional NTNX-Request-Id for tracking
            
        Returns:
            Dictionary containing task ID to monitor the deletion progress
        """
        try:
            logger.info(f"Deleting recovery point: {ext_id}")
            
            headers = {}
            if request_id:
                headers["NTNX-Request-Id"] = request_id
            
            response = await self.client.delete(f"/recovery-points/{ext_id}", headers=headers)
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Recovery point deletion initiated: {ext_id}")
            
            return {
                "success": True,
                "data": data,
                "endpoint": f"/recovery-points/{ext_id}",
                "task_id": data.get("data", {}).get("extId")
            }
            
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error deleting recovery point: {e.response.status_code} - {e.response.text}")
            return {
                "success": False,
                "error": f"HTTP {e.response.status_code}",
                "message": e.response.text,
                "endpoint": f"/recovery-points/{ext_id}"
            }
        except Exception as e:
            logger.error(f"Error deleting recovery point: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "endpoint": f"/recovery-points/{ext_id}"
            }
    
    async def get_vm_recovery_point(
        self,
        recovery_point_ext_id: str,
        vm_recovery_point_ext_id: str
    ) -> Dict[str, Any]:
        """
        Get VM recovery point details within a recovery point
        
        Args:
            recovery_point_ext_id: External ID of the parent recovery point
            vm_recovery_point_ext_id: External ID of the VM recovery point
            
        Returns:
            Dictionary containing VM recovery point details
        """
        try:
            logger.info(f"Getting VM recovery point: {vm_recovery_point_ext_id} from recovery point: {recovery_point_ext_id}")
            
            endpoint = f"/recovery-points/{recovery_point_ext_id}/vm-recovery-points/{vm_recovery_point_ext_id}"
            response = await self.client.get(endpoint)
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Successfully retrieved VM recovery point: {vm_recovery_point_ext_id}")
            
            return {
                "success": True,
                "data": data,
                "endpoint": endpoint
            }
            
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error getting VM recovery point: {e.response.status_code} - {e.response.text}")
            return {
                "success": False,
                "error": f"HTTP {e.response.status_code}",
                "message": e.response.text,
                "endpoint": f"/recovery-points/{recovery_point_ext_id}/vm-recovery-points/{vm_recovery_point_ext_id}"
            }
        except Exception as e:
            logger.error(f"Error getting VM recovery point: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "endpoint": f"/recovery-points/{recovery_point_ext_id}/vm-recovery-points/{vm_recovery_point_ext_id}"
            }
    
    async def restore_from_recovery_point(
        self,
        ext_id: str,
        restore_config: Dict[str, Any],
        request_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Restore entities from a recovery point
        
        Args:
            ext_id: External ID of the recovery point to restore from
            restore_config: Restoration configuration data
            request_id: Optional NTNX-Request-Id for tracking
            
        Returns:
            Dictionary containing task ID to monitor the restore progress
        """
        try:
            logger.info(f"Restoring from recovery point: {ext_id}")
            
            headers = {}
            if request_id:
                headers["NTNX-Request-Id"] = request_id
            
            endpoint = f"/recovery-points/{ext_id}/$actions/restore"
            response = await self.client.post(endpoint, json=restore_config, headers=headers)
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Restore operation initiated from recovery point: {ext_id}")
            
            return {
                "success": True,
                "data": data,
                "endpoint": endpoint,
                "task_id": data.get("data", {}).get("extId")
            }
            
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error restoring from recovery point: {e.response.status_code} - {e.response.text}")
            return {
                "success": False,
                "error": f"HTTP {e.response.status_code}",
                "message": e.response.text,
                "endpoint": f"/recovery-points/{ext_id}/$actions/restore"
            }
        except Exception as e:
            logger.error(f"Error restoring from recovery point: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "endpoint": f"/recovery-points/{ext_id}/$actions/restore"
            }
    
    async def replicate_recovery_point(
        self,
        ext_id: str,
        replication_config: Dict[str, Any],
        request_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Replicate a recovery point to a remote cluster
        
        Args:
            ext_id: External ID of the recovery point to replicate
            replication_config: Replication configuration data
            request_id: Optional NTNX-Request-Id for tracking
            
        Returns:
            Dictionary containing task ID to monitor the replication progress
        """
        try:
            logger.info(f"Replicating recovery point: {ext_id}")
            
            headers = {}
            if request_id:
                headers["NTNX-Request-Id"] = request_id
            
            endpoint = f"/recovery-points/{ext_id}/$actions/replicate"
            response = await self.client.post(endpoint, json=replication_config, headers=headers)
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Replication initiated for recovery point: {ext_id}")
            
            return {
                "success": True,
                "data": data,
                "endpoint": endpoint,
                "task_id": data.get("data", {}).get("extId")
            }
            
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error replicating recovery point: {e.response.status_code} - {e.response.text}")
            return {
                "success": False,
                "error": f"HTTP {e.response.status_code}",
                "message": e.response.text,
                "endpoint": f"/recovery-points/{ext_id}/$actions/replicate"
            }
        except Exception as e:
            logger.error(f"Error replicating recovery point: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "endpoint": f"/recovery-points/{ext_id}/$actions/replicate"
            }
    
    async def set_recovery_point_expiration_time(
        self,
        ext_id: str,
        expiration_config: Dict[str, Any],
        request_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Set or update the expiration time of a recovery point
        
        Args:
            ext_id: External ID of the recovery point
            expiration_config: Expiration time configuration
            request_id: Optional NTNX-Request-Id for tracking
            
        Returns:
            Dictionary containing task ID to monitor the operation progress
        """
        try:
            logger.info(f"Setting expiration time for recovery point: {ext_id}")
            
            headers = {}
            if request_id:
                headers["NTNX-Request-Id"] = request_id
            
            endpoint = f"/recovery-points/{ext_id}/$actions/set-expiration-time"
            response = await self.client.post(endpoint, json=expiration_config, headers=headers)
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Expiration time update initiated for recovery point: {ext_id}")
            
            return {
                "success": True,
                "data": data,
                "endpoint": endpoint,
                "task_id": data.get("data", {}).get("extId")
            }
            
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error setting expiration time: {e.response.status_code} - {e.response.text}")
            return {
                "success": False,
                "error": f"HTTP {e.response.status_code}",
                "message": e.response.text,
                "endpoint": f"/recovery-points/{ext_id}/$actions/set-expiration-time"
            }
        except Exception as e:
            logger.error(f"Error setting expiration time: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "endpoint": f"/recovery-points/{ext_id}/$actions/set-expiration-time"
            }
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()
        logger.info("V4 Endpoints handler closed")


# Example usage and testing
async def test_v4_endpoints():
    """Test function for V4 endpoints integration"""
    handler = V4EndpointsHandler()
    
    try:
        print("=" * 80)
        print("Testing Recovery Points API Integration")
        print("=" * 80)
        
        # Test 1: List recovery points
        print("\n1. Listing recovery points (first 10)...")
        result = await handler.list_recovery_points(page=0, limit=10)
        print(f"   Status: {'✓ Success' if result['success'] else '✗ Failed'}")
        if result['success']:
            print(f"   Found {len(result.get('data', {}).get('data', []))} recovery points")
        else:
            print(f"   Error: {result.get('error')} - {result.get('message')}")
        
        # Test 2: Get specific recovery point (example ID - replace with actual ID)
        print("\n2. Getting specific recovery point...")
        # Uncomment and replace with actual recovery point ID to test
        # result = await handler.get_recovery_point_by_id("your-recovery-point-id")
        # print(f"   Status: {'✓ Success' if result['success'] else '✗ Failed'}")
        print("   Skipped - requires valid recovery point ID")
        
        # Test 3: Generic read action
        print("\n3. Testing generic read action...")
        result = await handler.execute_read_action("/recovery-points", {"$limit": 5})
        print(f"   Status: {'✓ Success' if result['success'] else '✗ Failed'}")
        
        print("\n" + "=" * 80)
        print("Test completed!")
        print("=" * 80)
        
    except Exception as e:
        print(f"Error during testing: {str(e)}")
    finally:
        await handler.close()


async def test_recovery_points_operations():
    """Comprehensive test for all recovery points operations"""
    handler = V4EndpointsHandler()
    
    try:
        print("\n" + "=" * 80)
        print("Recovery Points API - Comprehensive Test")
        print("=" * 80)
        
        # List all recovery points
        print("\n1. List Recovery Points:")
        result = await handler.list_recovery_points(limit=5)
        print(f"   {'✓' if result['success'] else '✗'} {result}")
        
        # Add more tests here based on your needs
        # Example: Create, restore, replicate, etc.
        
        print("\n" + "=" * 80)
        
    finally:
        await handler.close()


if __name__ == "__main__":
    import asyncio
    
    # Suppress SSL warnings for self-signed certificates
    import warnings
    warnings.filterwarnings('ignore', message='Unverified HTTPS request')
    
    # Run tests
    asyncio.run(test_v4_endpoints())

