# Dockerfile for Hugging Face Spaces deployment

FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    git \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Install additional dependencies for Hugging Face
RUN pip install --no-cache-dir fastapi uvicorn[standard]

# Copy application code
COPY huggingface_app.py app.py

# Create static directory
RUN mkdir -p static/videos

# Expose port
EXPOSE 7860

# Run the application
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "7860"]
