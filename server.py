import os
from datetime import datetime, timedelta
from typing import Any
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Create unified MCP server
mcp = FastMCP(name="UnifiedServer", stateless_http=True)
# Create a combined lifespan to manage both session managers
@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):
    async with contextlib.AsyncExitStack() as stack:
        await stack.enter_async_context(cloudwatch_mcp.session_manager.run())
        await stack.enter_async_context(slack_mcp.session_manager.run())
        yield


app = FastAPI(lifespan=lifespan)
app.mount("/cloudwatch", cloudwatch_mcp.streamable_http_app())
app.mount("/slack", slack_mcp.streamable_http_app())

PORT = os.environ.get("PORT", 10000)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=PORT)
