# Use Python 3.11 as requested
FROM python:3.11-slim

# Prevent Python from writing pyc files and buffering stdout (essential for Cloud Logging)
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Create a non-root user for security (Best Practice)
RUN useradd -m -u 1000 agentuser

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Change ownership to the non-root user
RUN chown -R agentuser:agentuser /app

# Switch to non-root user
USER agentuser

# Cloud Run injects the PORT environment variable.
# Ensure your main.py listens on os.environ.get("PORT", 8080)
CMD ["python", "app/main.py"]