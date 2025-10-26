import os
from typing import Any
from mcp.server.fastmcp import FastMCP

mcp = FastMCP(name="SlackServer", stateless_http=True)


@mcp.tool(description="Send messages to a Slack channel")
async def sendMessage(text: str) -> dict[str, Any]:
    """
    Send a message to a Slack channel.
    
    Args:
        text: The message text to send
    
    Returns:
        Success message with channel ID and timestamp
    """
    import aiohttp
    
    # Validate environment variables
    bot_token = os.environ.get("SLACK_BOT_TOKEN")
    channel = os.environ.get("SLACK_CHANNEL_ID")
    
    if not bot_token:
        raise ValueError("SLACK_BOT_TOKEN environment variable is not configured")
    
    if not channel:
        raise ValueError("SLACK_CHANNEL_ID environment variable is not configured")
    
    if not text or not text.strip():
        raise ValueError("Message text is required and cannot be empty")
    
    try:
        # Call Slack API
        url = "https://slack.com/api/chat.postMessage"
        headers = {
            "Authorization": f"Bearer {bot_token}",
            "Content-Type": "application/json"
        }
        payload = {
            "channel": channel,
            "text": text
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=payload, headers=headers) as response:
                result = await response.json()
                
                if not result.get("ok"):
                    error = result.get("error", "Unknown error")
                    raise Exception(f"Slack API error: {error}")
                
                return {
                    "success": True,
                    "channel": result.get("channel"),
                    "timestamp": result.get("ts"),
                    "message": f"Message sent successfully to {channel}"
                }
                
    except Exception as e:
        if "Slack API error" in str(e):
            raise
        raise Exception(f"Failed to send Slack message: {str(e)}")
