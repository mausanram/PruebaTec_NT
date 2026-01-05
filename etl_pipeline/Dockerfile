# Base Image: Use a lightweight version of Python 3.9 (Debian Slim)
# This keeps the container size small (~150MB) compared to the full version (~900MB).
FROM python:3.9-slim

# Environment Variables
# PYTHONDONTWRITEBYTECODE: Prevents Python from writing .pyc files (useless in containers).
# PYTHONUNBUFFERED: Ensures logs are sent directly to the terminal (real-time logging).
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set the working directory inside the container
WORKDIR /app

# Install Dependencies
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Default Command
CMD ["python", "-m", "src.etl.main"]