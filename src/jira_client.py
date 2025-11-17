"""
JIRA client for managing organizations.
"""
import logging
from typing import List, Dict, Any, Optional
from atlassian import Jira

logger = logging.getLogger(__name__)


class JiraClient:
    """Client for interacting with JIRA API."""
    
    def __init__(self, url: str, email: str, api_token: str):
        """
        Initialize JIRA client.
        
        Args:
            url: JIRA instance URL
            email: JIRA account email
            api_token: JIRA API token
        """
        self.jira = Jira(
            url=url,
            username=email,
            password=api_token,
            cloud=True
        )
        self.url = url
        logger.info(f"Initialized JIRA client for {url}")
    
    def get_organization(self, organization_id: str) -> Optional[Dict[str, Any]]:
        """
        Get an organization by ID.
        
        Args:
            organization_id: Organization ID
            
        Returns:
            Organization data or None if not found
        """
        try:
            # Note: The atlassian-python-api library may not have direct organization support
            # This is a placeholder for the actual implementation
            # You may need to use the requests library directly for organization endpoints
            logger.debug(f"Fetching organization: {organization_id}")
            # This would need to be implemented based on JIRA's API
            return None
        except Exception as e:
            logger.warning(f"Organization {organization_id} not found: {e}")
            return None
    
    def search_organizations(self, query: str = "") -> List[Dict[str, Any]]:
        """
        Search for organizations.
        
        Args:
            query: Search query
            
        Returns:
            List of organizations
        """
        try:
            # This is a placeholder - actual implementation depends on JIRA API version
            logger.debug(f"Searching organizations with query: {query}")
            # You may need to implement this using direct API calls
            return []
        except Exception as e:
            logger.error(f"Error searching organizations: {e}")
            return []
    
    def create_organization(self, name: str, **kwargs) -> Dict[str, Any]:
        """
        Create a new organization.
        
        Args:
            name: Organization name
            **kwargs: Additional organization attributes
            
        Returns:
            Created organization data
        """
        logger.info(f"Creating organization: {name}")
        
        # Build organization payload
        payload = {
            "name": name,
            **kwargs
        }
        
        try:
            # This is a placeholder - you'll need to implement using JIRA's organization API
            # The endpoint is typically: /rest/servicedeskapi/organization
            import requests
            
            response = requests.post(
                f"{self.url}/rest/servicedeskapi/organization",
                json=payload,
                auth=(self.jira._session.auth[0], self.jira._session.auth[1]),
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            
            result = response.json()
            logger.info(f"Created organization with ID: {result.get('id')}")
            return result
            
        except Exception as e:
            logger.error(f"Error creating organization '{name}': {e}")
            raise
    
    def update_organization(self, organization_id: str, name: str = None, **kwargs) -> Dict[str, Any]:
        """
        Update an existing organization.
        
        Args:
            organization_id: Organization ID
            name: New organization name (optional)
            **kwargs: Additional organization attributes to update
            
        Returns:
            Updated organization data
        """
        logger.info(f"Updating organization: {organization_id}")
        
        # Build update payload
        payload = {}
        if name:
            payload["name"] = name
        payload.update(kwargs)
        
        try:
            # This is a placeholder - you'll need to implement using JIRA's organization API
            import requests
            
            response = requests.put(
                f"{self.url}/rest/servicedeskapi/organization/{organization_id}",
                json=payload,
                auth=(self.jira._session.auth[0], self.jira._session.auth[1]),
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            
            result = response.json()
            logger.info(f"Updated organization: {organization_id}")
            return result
            
        except Exception as e:
            logger.error(f"Error updating organization '{organization_id}': {e}")
            raise
    
    def get_or_create_organization(self, customer_id: str, customer_name: str, **kwargs) -> Dict[str, Any]:
        """
        Get an existing organization or create it if it doesn't exist.
        
        Args:
            customer_id: Customer ID (used as unique identifier)
            customer_name: Customer name
            **kwargs: Additional organization attributes
            
        Returns:
            Organization data
        """
        # Search for existing organization
        organizations = self.search_organizations(customer_name)
        
        # Check if organization exists
        for org in organizations:
            if org.get('name') == customer_name:
                logger.info(f"Found existing organization: {customer_name}")
                return org
        
        # Create new organization if not found
        logger.info(f"Organization not found, creating: {customer_name}")
        return self.create_organization(customer_name, **kwargs)
