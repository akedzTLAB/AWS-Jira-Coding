# AWS Athena to JIRA Organizations Sync

This project synchronizes AWS customer data from Amazon Athena queries to JIRA organizations.

## Features

- Query customer data from AWS Athena
- Create or update JIRA organizations based on customer data
- Configurable mapping between Athena results and JIRA organization fields
- Logging and error handling
- Environment-based configuration

## Prerequisites

- Python 3.8 or higher
- AWS account with Athena access
- JIRA account with organization management permissions
- AWS credentials configured (via AWS CLI or environment variables)

## Installation

1. Clone this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and configure your settings:
   ```bash
   cp .env.example .env
   ```
4. Update `.env` with your AWS and JIRA credentials

## Configuration

Edit the `.env` file with your specific settings:

- `AWS_REGION`: Your AWS region (e.g., us-east-1)
- `ATHENA_DATABASE`: Your Athena database name
- `ATHENA_OUTPUT_LOCATION`: S3 bucket for Athena query results
- `ATHENA_QUERY`: The SQL query to retrieve customer data
- `JIRA_URL`: Your JIRA instance URL
- `JIRA_EMAIL`: Your JIRA account email
- `JIRA_API_TOKEN`: Your JIRA API token
- `DRY_RUN`: Set to 'true' for testing without making changes

## Usage

Run the sync script:

```bash
python main.py
```

For a dry run (no actual changes to JIRA):

```bash
python main.py --dry-run
```

## Project Structure

```
.
├── main.py                 # Entry point
├── src/
│   ├── athena_client.py    # AWS Athena integration
│   ├── jira_client.py      # JIRA API integration
│   ├── sync_service.py     # Main synchronization logic
│   └── utils.py            # Utility functions
├── config/
│   └── config.py           # Configuration management
├── requirements.txt        # Python dependencies
├── .env.example            # Example environment variables
└── README.md              # This file
```

## Expected Athena Query Result Format

Your Athena query should return results with the following columns (customize as needed):

- `customer_id`: Unique identifier for the customer
- `customer_name`: Name of the customer/organization
- `email`: Contact email
- `account_id`: AWS account ID (optional)

Example query:

```sql
SELECT 
    customer_id,
    customer_name,
    contact_email as email,
    aws_account_id as account_id
FROM your_customer_table
WHERE status = 'active'
```

## Logging

Logs are written to `sync.log` and also displayed in the console.

## License

MIT
