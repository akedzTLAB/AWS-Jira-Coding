"""
Main entry point for AWS-JIRA customer synchronization.
"""
import sys
import logging
from config.config import Config
from src.athena_client import AthenaClient
from src.jira_client import JiraClient
from src.sync_service import SyncService
from src.utils import setup_logging

logger = logging.getLogger(__name__)


def main():
    """Main function to run the sync process."""
    try:
        # Parse command line arguments
        dry_run = '--dry-run' in sys.argv or Config.DRY_RUN
        
        # Setup logging
        setup_logging(Config.LOG_LEVEL)
        logger.info("=" * 60)
        logger.info("AWS Athena to JIRA Organizations Sync")
        logger.info("=" * 60)
        
        # Validate configuration
        Config.validate()
        logger.info("Configuration validated successfully")
        
        # Initialize clients
        logger.info("Initializing clients...")
        
        athena_client = AthenaClient(
            region=Config.AWS_REGION,
            database=Config.ATHENA_DATABASE,
            output_location=Config.ATHENA_OUTPUT_LOCATION
        )
        
        jira_client = JiraClient(
            url=Config.JIRA_URL,
            email=Config.JIRA_EMAIL,
            api_token=Config.JIRA_API_TOKEN
        )
        
        # Initialize sync service
        sync_service = SyncService(
            athena_client=athena_client,
            jira_client=jira_client,
            dry_run=dry_run
        )
        
        # Run synchronization
        logger.info("Starting synchronization process...")
        stats = sync_service.sync_customers(Config.ATHENA_QUERY)
        
        # Display results
        logger.info("=" * 60)
        logger.info("Synchronization Results:")
        logger.info(f"  Total customers: {stats['total']}")
        logger.info(f"  Created: {stats['created']}")
        logger.info(f"  Updated: {stats['updated']}")
        logger.info(f"  Skipped: {stats['skipped']}")
        logger.info(f"  Failed: {stats['failed']}")
        logger.info("=" * 60)
        
        # Exit with appropriate status code
        if stats['failed'] > 0:
            logger.warning("Some customers failed to sync")
            sys.exit(1)
        else:
            logger.info("Synchronization completed successfully")
            sys.exit(0)
            
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
