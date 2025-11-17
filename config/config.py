"""
Configuration management for AWS-JIRA sync project.
Loads environment variables and provides configuration access.
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Configuration class for accessing environment variables."""
    
    # AWS Configuration
    AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
    ATHENA_DATABASE = os.getenv('ATHENA_DATABASE')
    ATHENA_OUTPUT_LOCATION = os.getenv('ATHENA_OUTPUT_LOCATION')
    ATHENA_QUERY = os.getenv('ATHENA_QUERY')
    
    # JIRA Configuration
    JIRA_URL = os.getenv('JIRA_URL')
    JIRA_EMAIL = os.getenv('JIRA_EMAIL')
    JIRA_API_TOKEN = os.getenv('JIRA_API_TOKEN')
    
    # Sync Configuration
    DRY_RUN = os.getenv('DRY_RUN', 'false').lower() == 'true'
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    @classmethod
    def validate(cls):
        """Validate that required configuration is present."""
        required_vars = [
            ('ATHENA_DATABASE', cls.ATHENA_DATABASE),
            ('ATHENA_OUTPUT_LOCATION', cls.ATHENA_OUTPUT_LOCATION),
            ('ATHENA_QUERY', cls.ATHENA_QUERY),
            ('JIRA_URL', cls.JIRA_URL),
            ('JIRA_EMAIL', cls.JIRA_EMAIL),
            ('JIRA_API_TOKEN', cls.JIRA_API_TOKEN),
        ]
        
        missing = [name for name, value in required_vars if not value]
        
        if missing:
            raise ValueError(f"Missing required configuration: {', '.join(missing)}")
        
        return True
