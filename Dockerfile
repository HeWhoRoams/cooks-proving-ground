FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt* ./
RUN pip install --no-cache-dir fastapi uvicorn pydantic python-multipart pyyaml httpx

# Copy repository
COPY . .

# Expose port
EXPOSE 8000

# Run Uvicorn bound to all interfaces
CMD ["python", "-m", "uvicorn", "web.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
