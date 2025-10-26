FROM python:3.12-slim

WORKDIR /app

# Copy dependency files
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY server.py .

# Expose port
EXPOSE 8080

# Run the server
CMD ["python", "-m", "fastmcp", "run", "server.py", "--transport", "streamable-http", "--port", "8080"]
