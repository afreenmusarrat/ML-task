# Base image
FROM python:3.9-slim

# Set working directory inside the container
WORKDIR /app

# Copy requirement and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy all project files into the container
COPY run.py .
COPY config.yaml .
COPY data.csv .

# Default command to run script with the required arguments
CMD ["python", "run.py", "--input", "data.csv", "--config", "config.yaml", "--output", "metrics.json", "--log-file", "run.log"]