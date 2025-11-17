"""
Utility functions for the sync service.
"""
import logging
from typing import Dict, Any


def setup_logging(log_level: str = 'INFO'):
    """
    Configure logging for the application.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    """
    numeric_level = getattr(logging, log_level.upper(), logging.INFO)
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(numeric_level)
    console_handler.setFormatter(formatter)
    
    # File handler
    file_handler = logging.FileHandler('sync.log')
    file_handler.setLevel(numeric_level)
    file_handler.setFormatter(formatter)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(numeric_level)
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)


def sanitize_customer_data(customer: Dict[str, Any]) -> Dict[str, Any]:
    """
    Sanitize and validate customer data.
    
    Args:
        customer: Raw customer data from Athena
        
    Returns:
        Sanitized customer data
    """
    # Remove any None values and empty strings
    sanitized = {k: v for k, v in customer.items() if v}
    
    # Ensure required fields are present
    required_fields = ['customer_id', 'customer_name']
    for field in required_fields:
        if field not in sanitized:
            raise ValueError(f"Missing required field: {field}")
    
    return sanitized


def format_organization_name(name: str) -> str:
    """
    Format organization name to meet JIRA requirements.
    
    Args:
        name: Raw organization name
        
    Returns:
        Formatted organization name
    """
    # Trim whitespace
    name = name.strip()
    
    # Ensure name is not empty
    if not name:
        raise ValueError("Organization name cannot be empty")
    
    # JIRA organization names typically have a max length
    max_length = 255
    if len(name) > max_length:
        name = name[:max_length]
    
    return name
