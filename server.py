import contextlib
from fastapi import FastAPI
from cloudwatch_server import mcp as cloudwatch_mcp
from slack_server import mcp as slack_mcp
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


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
