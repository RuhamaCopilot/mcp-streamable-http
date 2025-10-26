import os
from datetime import datetime, timedelta
from typing import Any
from mcp.server.fastmcp import FastMCP

mcp = FastMCP(name="CloudWatchServer", stateless_http=True)


@mcp.tool(description="Retrieve CloudWatch log events containing API_ERROR or EXTERNAL_API_ERROR")
async def getLogs() -> list[dict[str, Any]]:
    """
    Retrieve CloudWatch log events containing 'API_ERROR' or 'EXTERNAL_API_ERROR'.
    Automatically queries logs from the last hour, limited to 20 events.
    """
    import boto3
    from botocore.exceptions import ClientError
    
    # Validate environment variables
    log_group = os.environ.get("CLOUDWATCH_LOG_GROUP")
    region = os.environ.get("AWS_REGION")
    
    if not log_group:
        raise ValueError("CLOUDWATCH_LOG_GROUP environment variable is not configured")
    
    if not region:
        raise ValueError("AWS_REGION environment variable is not configured")
    
    # Check for AWS credentials
    if not (os.environ.get("AWS_ACCESS_KEY_ID") and os.environ.get("AWS_SECRET_ACCESS_KEY")):
        raise ValueError("AWS credentials (AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY) are not configured")
    
    try:
        # Initialize CloudWatch Logs client
        client = boto3.client('logs', region_name=region)
        
        # Set time range: last hour
        end_time = datetime.now()
        start_time = end_time - timedelta(hours=1)
        
        # Convert to milliseconds since epoch
        start_time_ms = int(start_time.timestamp() * 1000)
        end_time_ms = int(end_time.timestamp() * 1000)
        
        # Query for error logs
        filter_pattern = '?"API_ERROR" ?"EXTERNAL_API_ERROR"'
        
        response = client.filter_log_events(
            logGroupName=log_group,
            startTime=start_time_ms,
            endTime=end_time_ms,
            filterPattern=filter_pattern,
            limit=20
        )
        
        # Format results
        results = []
        for event in response.get('events', []):
            results.append({
                'timestamp': datetime.fromtimestamp(event['timestamp'] / 1000).isoformat(),
                'message': event['message']
            })
        
        return results
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_message = e.response['Error']['Message']
        raise Exception(f"CloudWatch API error ({error_code}): {error_message}")
    except Exception as e:
        raise Exception(f"Failed to retrieve logs: {str(e)}")
