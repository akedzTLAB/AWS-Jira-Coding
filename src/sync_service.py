"""
Synchronization service for syncing AWS customers to JIRA organizations.
"""
import logging
from typing import List, Dict, Any
from src.athena_client import AthenaClient
from src.jira_client import JiraClient
from src.utils import sanitize_customer_data, format_organization_name

logger = logging.getLogger(__name__)


class SyncService:
    """Service for synchronizing AWS customers to JIRA organizations."""
    
    def __init__(self, athena_client: AthenaClient, jira_client: JiraClient, dry_run: bool = False):
        """
        Initialize sync service.
        
        Args:
            athena_client: Athena client instance
            jira_client: JIRA client instance
            dry_run: If True, don't make actual changes to JIRA
        """
        self.athena_client = athena_client
        self.jira_client = jira_client
        self.dry_run = dry_run
        
        if self.dry_run:
            logger.warning("Running in DRY RUN mode - no changes will be made to JIRA")
    
    def sync_customers(self, query: str) -> Dict[str, Any]:
        """
        Sync customers from Athena to JIRA organizations.
        
        Args:
            query: Athena SQL query to fetch customers
            
        Returns:
            Summary of sync operation
        """
        logger.info("Starting customer synchronization")
        
        # Fetch customers from Athena
        customers = self.athena_client.execute_query(query)
        logger.info(f"Retrieved {len(customers)} customers from Athena")
        
        # Track sync statistics
        stats = {
            'total': len(customers),
            'created': 0,
            'updated': 0,
            'failed': 0,
            'skipped': 0
        }
        
        # Process each customer
        for idx, customer in enumerate(customers, 1):
            logger.info(f"Processing customer {idx}/{len(customers)}")
            
            try:
                result = self._process_customer(customer)
                
                if result == 'created':
                    stats['created'] += 1
                elif result == 'updated':
                    stats['updated'] += 1
                elif result == 'skipped':
                    stats['skipped'] += 1
                    
            except Exception as e:
                logger.error(f"Failed to process customer {customer.get('customer_id', 'unknown')}: {e}")
                stats['failed'] += 1
        
        # Log summary
        logger.info("Synchronization completed")
        logger.info(f"Summary: {stats}")
        
        return stats
    
    def _process_customer(self, customer: Dict[str, Any]) -> str:
        """
        Process a single customer.
        
        Args:
            customer: Customer data from Athena
            
        Returns:
            Action taken ('created', 'updated', or 'skipped')
        """
        # Sanitize customer data
        customer = sanitize_customer_data(customer)
        
        customer_id = customer.get('customer_id')
        customer_name = customer.get('customer_name')
        
        logger.debug(f"Processing customer: {customer_id} - {customer_name}")
        
        # Format organization name
        org_name = format_organization_name(customer_name)
        
        # Prepare additional fields
        additional_fields = self._prepare_organization_fields(customer)
        
        if self.dry_run:
            logger.info(f"[DRY RUN] Would create/update organization: {org_name}")
            return 'skipped'
        
        # Get or create organization in JIRA
        try:
            organization = self.jira_client.get_or_create_organization(
                customer_id=customer_id,
                customer_name=org_name,
                **additional_fields
            )
            
            # Determine if it was created or updated
            # This is a simplification - you might need to track this differently
            logger.info(f"Synced organization: {org_name}")
            return 'created'  # or 'updated' based on actual logic
            
        except Exception as e:
            logger.error(f"Error syncing customer {customer_id}: {e}")
            raise
    
    def _prepare_organization_fields(self, customer: Dict[str, Any]) -> Dict[str, Any]:
        """
        Prepare organization fields from customer data.
        
        Args:
            customer: Customer data
            
        Returns:
            Dictionary of organization fields
        """
        fields = {}
        
        # Map customer fields to organization fields
        # Customize this based on your specific requirements
        
        if 'email' in customer:
            fields['email'] = customer['email']
        
        if 'account_id' in customer:
            fields['account_id'] = customer['account_id']
        
        # Add any other custom fields
        # Example: fields['description'] = f"AWS Account: {customer.get('account_id', 'N/A')}"
        
        return fields
