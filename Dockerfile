FROM python:3.12-slim

WORKDIR /app

# Install uv for faster dependency management
RUN pip install uv

# Copy dependency files
COPY pyproject.toml .

# Install dependencies
RUN uv pip install --system -r pyproject.toml

# Copy application code
COPY server.py .
COPY .env .

# Expose port
EXPOSE 8080

# Run the server
CMD ["python", "-m", "uvicorn", "server:mcp.streamable_http_app()", "--host", "0.0.0.0", "--port", "8080", "--factory"]
