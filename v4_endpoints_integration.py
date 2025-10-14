"""
V4 Endpoints Integration Module
Handles integration with existing V4 API endpoints
Includes Recovery Points API integration for Nutanix Data Protection
Owner: @Vaibhav
"""

import os
import logging
import uuid
from typing import Dict, Any, Optional, List
import httpx
from dotenv import load_dotenv
import base64

load_dotenv()
logger = logging.getLogger(__name__)


class V4EndpointsHandler:
    """Handler for V4 API endpoints integration"""
    
    @staticmethod
    def _generate_request_id() -> str:
        """
        Generate a unique NTNX-Request-Id (UUID v4)
        
        Returns:
            UUID string in the format required by Nutanix API
        """
        return str(uuid.uuid4())
    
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
        
        # Extract PC base URL for VM and VG API endpoints
        # Base URL format: https://{pc-ip}:9440/api/dataprotection/v4.0/config
        import re
        match = re.search(r'(https?://[^/]+)', self.base_url)
        self.pc_base_url = match.group(1) if match else "https://localhost:9440"
        
        logger.info(f"V4 Endpoints handler initialized with base URL: {self.base_url}")
        logger.info(f"PC base URL extracted: {self.pc_base_url}")
    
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
        method: str = "POST",
        request_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Execute a write action using POST/PUT/PATCH endpoint
        
        Args:
            endpoint: The V4 endpoint path
            data: Data to send in the request body
            method: HTTP method (POST, PUT, PATCH)
            request_id: Optional NTNX-Request-Id, will be auto-generated if not provided
            
        Returns:
            Dictionary containing the response data
        """
        try:
            # Generate request ID if not provided (REQUIRED for all POST/PUT/PATCH)
            if not request_id:
                request_id = self._generate_request_id()
            
            headers = {"NTNX-Request-Id": request_id}
            
            logger.info(f"Executing WRITE action ({method}) on endpoint: {endpoint} with Request-Id: {request_id}")
            
            if method.upper() == "POST":
                response = await self.client.post(endpoint, json=data, headers=headers)
            elif method.upper() == "PUT":
                response = await self.client.put(endpoint, json=data, headers=headers)
            elif method.upper() == "PATCH":
                response = await self.client.patch(endpoint, json=data, headers=headers)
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
        parameters: Optional[Dict[str, Any]] = None,
        request_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Execute a delete action using DELETE endpoint
        
        Args:
            endpoint: The V4 endpoint path
            parameters: Query parameters for the request
            request_id: Optional NTNX-Request-Id, will be auto-generated if not provided
            
        Returns:
            Dictionary containing the response data
        """
        try:
            # Generate request ID if not provided (REQUIRED for all DELETE)
            if not request_id:
                request_id = self._generate_request_id()
            
            headers = {"NTNX-Request-Id": request_id}
            
            logger.info(f"Executing DELETE action on endpoint: {endpoint} with Request-Id: {request_id}")
            
            response = await self.client.delete(endpoint, params=parameters, headers=headers)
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
            # Generate request ID if not provided
            if not request_id:
                request_id = self._generate_request_id()
            
            headers = {"NTNX-Request-Id": request_id}
            
            logger.info(f"Creating recovery point with Request-Id: {request_id}")
            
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
            # Generate request ID if not provided
            if not request_id:
                request_id = self._generate_request_id()
            
            headers = {"NTNX-Request-Id": request_id}
            
            logger.info(f"Deleting recovery point: {ext_id} with Request-Id: {request_id}")
            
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
    
    def _build_recovery_point_restoration_spec(
        self,
        cluster_ext_id: Optional[str] = None,
        vm_recovery_point_ext_ids: Optional[List[str]] = None,
        volume_group_overrides: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Build a valid RecoveryPointRestorationSpec with required $objectType fields
        
        Args:
            cluster_ext_id: Optional cluster external ID (required for cloud recovery points)
            vm_recovery_point_ext_ids: List of VM recovery point external IDs to restore
            volume_group_overrides: List of volume group recovery point configurations
            
        Returns:
            Properly formatted restoration specification
        """
        spec = {
            "$objectType": "dataprotection.v4.config.RecoveryPointRestorationSpec"
        }
        
        # Add cluster ID if provided
        if cluster_ext_id:
            spec["clusterExtId"] = cluster_ext_id
        
        # Add VM recovery point overrides (must have at least 1 item if included)
        if vm_recovery_point_ext_ids and len(vm_recovery_point_ext_ids) > 0:
            spec["vmRecoveryPointRestoreOverrides"] = [
                {
                    "vmRecoveryPointExtId": vm_ext_id,
                    "$objectType": "dataprotection.v4.config.VmRecoveryPointRestoreOverride"
                }
                for vm_ext_id in vm_recovery_point_ext_ids[:30]  # Max 30 items
            ]
        
        # Add volume group recovery point overrides (must have at least 1 item if included)
        if volume_group_overrides and len(volume_group_overrides) > 0:
            vg_overrides = []
            for vg_override in volume_group_overrides[:30]:  # Max 30 items
                override_spec = {
                    "volumeGroupRecoveryPointExtId": vg_override.get("volumeGroupRecoveryPointExtId"),
                    "$objectType": "dataprotection.v4.config.VolumeGroupRecoveryPointRestoreOverride"
                }
                
                # Add volume group override spec if provided
                if "volumeGroupOverrideSpec" in vg_override:
                    vg_spec = vg_override["volumeGroupOverrideSpec"]
                    vg_spec["$objectType"] = "dataprotection.v4.config.VolumeGroupOverrideSpec"
                    override_spec["volumeGroupOverrideSpec"] = vg_spec
                
                vg_overrides.append(override_spec)
            
            spec["volumeGroupRecoveryPointRestoreOverrides"] = vg_overrides
        
        return spec
    
    async def restore_from_recovery_point(
        self,
        ext_id: str,
        restore_config: Optional[Dict[str, Any]] = None,
        request_id: Optional[str] = None,
        cluster_ext_id: Optional[str] = None,
        vm_recovery_point_ext_ids: Optional[List[str]] = None,
        volume_group_overrides: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Restore entities from a recovery point
        
        Args:
            ext_id: External ID of the recovery point to restore from
            restore_config: Optional pre-built restoration configuration (will be validated)
            request_id: Optional NTNX-Request-Id for tracking
            cluster_ext_id: Optional cluster external ID (required for cloud recovery points)
            vm_recovery_point_ext_ids: Optional list of specific VM recovery points to restore
            volume_group_overrides: Optional list of volume group recovery point configurations
            
        Returns:
            Dictionary containing task ID to monitor the restore progress
            
        Note:
            If restore_config is not provided, a spec will be built from the other parameters.
            If no specific VMs or volume groups are specified, ALL entities in the recovery
            point will be restored.
        """
        try:
            logger.info(f"Restoring from recovery point: {ext_id}")
            
            # Build or validate restore config
            if restore_config is None:
                # Build config from parameters
                restore_config = self._build_recovery_point_restoration_spec(
                    cluster_ext_id=cluster_ext_id,
                    vm_recovery_point_ext_ids=vm_recovery_point_ext_ids,
                    volume_group_overrides=volume_group_overrides
                )
                logger.info("Built restoration spec from parameters")
            else:
                # Ensure $objectType is present in provided config
                if "$objectType" not in restore_config:
                    restore_config["$objectType"] = "dataprotection.v4.config.RecoveryPointRestorationSpec"
                    logger.warning("Added missing $objectType to restore_config")
                
                # Validate arrays have at least 1 item if present
                if "vmRecoveryPointRestoreOverrides" in restore_config:
                    vm_overrides = restore_config["vmRecoveryPointRestoreOverrides"]
                    if not isinstance(vm_overrides, list) or len(vm_overrides) == 0:
                        logger.warning("Removing empty vmRecoveryPointRestoreOverrides array")
                        del restore_config["vmRecoveryPointRestoreOverrides"]
                    else:
                        # Ensure each override has $objectType
                        for override in vm_overrides:
                            if "$objectType" not in override:
                                override["$objectType"] = "dataprotection.v4.config.VmRecoveryPointRestoreOverride"
                
                if "volumeGroupRecoveryPointRestoreOverrides" in restore_config:
                    vg_overrides = restore_config["volumeGroupRecoveryPointRestoreOverrides"]
                    if not isinstance(vg_overrides, list) or len(vg_overrides) == 0:
                        logger.warning("Removing empty volumeGroupRecoveryPointRestoreOverrides array")
                        del restore_config["volumeGroupRecoveryPointRestoreOverrides"]
                    else:
                        # Ensure each override has $objectType
                        for override in vg_overrides:
                            if "$objectType" not in override:
                                override["$objectType"] = "dataprotection.v4.config.VolumeGroupRecoveryPointRestoreOverride"
            
            logger.info(f"Restore config: {restore_config}")
            
            # Generate request ID if not provided
            if not request_id:
                request_id = self._generate_request_id()
            
            headers = {"NTNX-Request-Id": request_id}
            
            logger.info(f"Restoring with Request-Id: {request_id}")
            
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
                "endpoint": f"/recovery-points/{ext_id}/$actions/restore",
                "details": e.response.text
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
            # Generate request ID if not provided
            if not request_id:
                request_id = self._generate_request_id()
            
            headers = {"NTNX-Request-Id": request_id}
            
            logger.info(f"Replicating recovery point: {ext_id} with Request-Id: {request_id}")
            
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
            # Generate request ID if not provided
            if not request_id:
                request_id = self._generate_request_id()
            
            headers = {"NTNX-Request-Id": request_id}
            
            logger.info(f"Setting expiration time for recovery point: {ext_id} with Request-Id: {request_id}")
            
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
    
    # ==================== ENTITY LISTING METHODS ====================
    
    async def list_vms(
        self,
        page: Optional[int] = None,
        limit: Optional[int] = None,
        filter: Optional[str] = None,
        orderby: Optional[str] = None,
        select: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        List all VMs with optional filtering and pagination
        Uses VMM v4.0 API endpoint
        
        Args:
            page: Page number for pagination (0-based)
            limit: Number of items per page
            filter: OData filter expression
            orderby: OData orderby expression
            select: OData select expression
            
        Returns:
            Dictionary containing list of VMs
        """
        try:
            logger.info("Listing VMs")
            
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
            
            # Construct full URL for VM endpoint
            vm_endpoint = f"{self.pc_base_url}/api/vmm/v4.0/ahv/config/vms"
            
            response = await self.client.get(vm_endpoint, params=params)
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Successfully retrieved {len(data.get('data', []))} VMs")
            
            return {
                "success": True,
                "data": data,
                "endpoint": "/api/vmm/v4.0/ahv/config/vms"
            }
            
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error listing VMs: {e.response.status_code} - {e.response.text}")
            return {
                "success": False,
                "error": f"HTTP {e.response.status_code}",
                "message": e.response.text,
                "endpoint": "/api/vmm/v4.0/ahv/config/vms"
            }
        except Exception as e:
            logger.error(f"Error listing VMs: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "endpoint": "/api/vmm/v4.0/ahv/config/vms"
            }
    
    async def list_volume_groups(
        self,
        page: Optional[int] = None,
        limit: Optional[int] = None,
        filter: Optional[str] = None,
        orderby: Optional[str] = None,
        select: Optional[str] = None,
        expand: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        List all volume groups with optional filtering and pagination
        Uses Volumes v4.0 API endpoint
        
        Args:
            page: Page number for pagination (0-based)
            limit: Number of items per page
            filter: OData filter expression
            orderby: OData orderby expression
            select: OData select expression
            expand: OData expand expression
            
        Returns:
            Dictionary containing list of volume groups
        """
        try:
            logger.info("Listing volume groups")
            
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
            if expand:
                params["$expand"] = expand
            
            # Construct full URL for VG endpoint
            vg_endpoint = f"{self.pc_base_url}/api/volumes/v4.0/config/volume-groups"
            
            response = await self.client.get(vg_endpoint, params=params)
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Successfully retrieved {len(data.get('data', []))} volume groups")
            
            return {
                "success": True,
                "data": data,
                "endpoint": "/api/volumes/v4.0/config/volume-groups"
            }
            
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error listing volume groups: {e.response.status_code} - {e.response.text}")
            return {
                "success": False,
                "error": f"HTTP {e.response.status_code}",
                "message": e.response.text,
                "endpoint": "/api/volumes/v4.0/config/volume-groups"
            }
        except Exception as e:
            logger.error(f"Error listing volume groups: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "endpoint": "/api/volumes/v4.0/config/volume-groups"
            }
    
    async def get_entity_protection_summary(
        self,
        vm_limit: Optional[int] = None,
        vg_limit: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Get a comprehensive summary of entity protection status
        
        Uses the protectionType field from VM and VG entities to determine 
        protection status directly, without needing to correlate with recovery points.
        
        Args:
            vm_limit: Maximum number of VMs to check (None for all)
            vg_limit: Maximum number of VGs to check (None for all)
            
        Returns:
            Dictionary containing:
            - summary: Overall statistics
            - protected_vms: List of protected VMs with details
            - unprotected_vms: List of unprotected VMs with details
            - protected_vgs: List of protected VGs with details
            - unprotected_vgs: List of unprotected VGs with details
        """
        try:
            logger.info("Generating entity protection summary using protectionType field")
            
            # Fetch entities in parallel
            import asyncio
            vms_result, vgs_result = await asyncio.gather(
                self.list_vms(limit=vm_limit),
                self.list_volume_groups(limit=vg_limit),
                return_exceptions=True
            )
            
            # Handle exceptions
            if isinstance(vms_result, Exception):
                logger.error(f"Error fetching VMs: {str(vms_result)}")
                vms_result = {"success": False, "data": {"data": []}}
            
            if isinstance(vgs_result, Exception):
                logger.error(f"Error fetching VGs: {str(vgs_result)}")
                vgs_result = {"success": False, "data": {"data": []}}
            
            # Extract entities
            vms = vms_result.get("data", {}).get("data", [])
            vgs = vgs_result.get("data", {}).get("data", [])
            
            # Categorize VMs based on protectionType field
            protected_vms = []
            unprotected_vms = []
            
            for vm in vms:
                vm_ext_id = vm.get("extId")
                vm_name = vm.get("name", "Unknown")
                protection_type = vm.get("protectionType", "UNKNOWN")
                
                vm_info = {
                    "extId": vm_ext_id,
                    "name": vm_name,
                    "protectionType": protection_type
                }
                
                # Check if VM is protected (protectionType != "UNPROTECTED")
                if protection_type and protection_type.upper() != "UNPROTECTED":
                    protected_vms.append(vm_info)
                else:
                    unprotected_vms.append(vm_info)
            
            # Categorize VGs based on protectionType field
            protected_vgs = []
            unprotected_vgs = []
            
            for vg in vgs:
                vg_ext_id = vg.get("extId")
                vg_name = vg.get("name", "Unknown")
                protection_type = vg.get("protectionType", "UNKNOWN")
                
                vg_info = {
                    "extId": vg_ext_id,
                    "name": vg_name,
                    "protectionType": protection_type
                }
                
                # Check if VG is protected (protectionType != "UNPROTECTED")
                if protection_type and protection_type.upper() != "UNPROTECTED":
                    protected_vgs.append(vg_info)
                else:
                    unprotected_vgs.append(vg_info)
            
            # Calculate summary statistics
            total_vms = len(vms)
            total_vgs = len(vgs)
            total_entities = total_vms + total_vgs
            
            protected_vm_count = len(protected_vms)
            protected_vg_count = len(protected_vgs)
            total_protected = protected_vm_count + protected_vg_count
            
            unprotected_vm_count = len(unprotected_vms)
            unprotected_vg_count = len(unprotected_vgs)
            total_unprotected = unprotected_vm_count + unprotected_vg_count
            
            protection_percentage = (total_protected / total_entities * 100) if total_entities > 0 else 0
            
            summary = {
                "total_entities": total_entities,
                "total_vms": total_vms,
                "total_vgs": total_vgs,
                "total_protected": total_protected,
                "protected_vms_count": protected_vm_count,
                "protected_vgs_count": protected_vg_count,
                "total_unprotected": total_unprotected,
                "unprotected_vms_count": unprotected_vm_count,
                "unprotected_vgs_count": unprotected_vg_count,
                "protection_percentage": round(protection_percentage, 2)
            }
            
            logger.info(f"Protection summary: {total_protected}/{total_entities} entities protected ({protection_percentage:.2f}%)")
            
            return {
                "success": True,
                "summary": summary,
                "protected_vms": protected_vms,
                "unprotected_vms": unprotected_vms,
                "protected_vgs": protected_vgs,
                "unprotected_vgs": unprotected_vgs
            }
            
        except Exception as e:
            logger.error(f"Error generating entity protection summary: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }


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

