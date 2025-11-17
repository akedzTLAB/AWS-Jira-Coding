"""
AWS Athena client for querying customer data.
"""
import boto3
import time
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


class AthenaClient:
    """Client for interacting with AWS Athena."""
    
    def __init__(self, region: str, database: str, output_location: str):
        """
        Initialize Athena client.
        
        Args:
            region: AWS region
            database: Athena database name
            output_location: S3 location for query results
        """
        self.client = boto3.client('athena', region_name=region)
        self.database = database
        self.output_location = output_location
        logger.info(f"Initialized Athena client for database '{database}' in region '{region}'")
    
    def execute_query(self, query: str, max_wait_time: int = 300) -> List[Dict[str, Any]]:
        """
        Execute an Athena query and return results.
        
        Args:
            query: SQL query to execute
            max_wait_time: Maximum time to wait for query completion (seconds)
            
        Returns:
            List of dictionaries representing query results
        """
        logger.info(f"Executing Athena query: {query[:100]}...")
        
        # Start query execution
        response = self.client.start_query_execution(
            QueryString=query,
            QueryExecutionContext={'Database': self.database},
            ResultConfiguration={'OutputLocation': self.output_location}
        )
        
        query_execution_id = response['QueryExecutionId']
        logger.info(f"Query execution started with ID: {query_execution_id}")
        
        # Wait for query to complete
        state = self._wait_for_query_completion(query_execution_id, max_wait_time)
        
        if state != 'SUCCEEDED':
            raise Exception(f"Query failed with state: {state}")
        
        # Get query results
        results = self._get_query_results(query_execution_id)
        logger.info(f"Query returned {len(results)} rows")
        
        return results
    
    def _wait_for_query_completion(self, query_execution_id: str, max_wait_time: int) -> str:
        """
        Wait for query to complete.
        
        Args:
            query_execution_id: Query execution ID
            max_wait_time: Maximum time to wait (seconds)
            
        Returns:
            Final query state
        """
        elapsed_time = 0
        while elapsed_time < max_wait_time:
            response = self.client.get_query_execution(
                QueryExecutionId=query_execution_id
            )
            
            state = response['QueryExecution']['Status']['State']
            
            if state in ['SUCCEEDED', 'FAILED', 'CANCELLED']:
                if state == 'FAILED':
                    reason = response['QueryExecution']['Status'].get('StateChangeReason', 'Unknown')
                    logger.error(f"Query failed: {reason}")
                return state
            
            logger.debug(f"Query state: {state}, waiting...")
            time.sleep(2)
            elapsed_time += 2
        
        raise TimeoutError(f"Query did not complete within {max_wait_time} seconds")
    
    def _get_query_results(self, query_execution_id: str) -> List[Dict[str, Any]]:
        """
        Get results from a completed query.
        
        Args:
            query_execution_id: Query execution ID
            
        Returns:
            List of dictionaries representing query results
        """
        results = []
        next_token = None
        column_names = []
        
        while True:
            params = {'QueryExecutionId': query_execution_id, 'MaxResults': 1000}
            if next_token:
                params['NextToken'] = next_token
            
            response = self.client.get_query_results(**params)
            
            # Get column names from first row
            if not results:
                column_info = response['ResultSet']['ResultSetMetadata']['ColumnInfo']
                column_names = [col['Name'] for col in column_info]
                
                # Skip header row
                rows = response['ResultSet']['Rows'][1:]
            else:
                rows = response['ResultSet']['Rows']
            
            # Convert rows to dictionaries
            for row in rows:
                values = [field.get('VarCharValue', '') for field in row['Data']]
                results.append(dict(zip(column_names, values)))
            
            # Check for more results
            next_token = response.get('NextToken')
            if not next_token:
                break
        
        return results
