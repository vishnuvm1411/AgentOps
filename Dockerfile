FROM python:3.11-slim

WORKDIR /app

# Copy requirements
COPY requirements-api.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements-api.txt

# Copy project
COPY . .

# Expose ports
EXPOSE 8000 8501

# Run FastAPI by default
CMD ["python", "api/main.py"]