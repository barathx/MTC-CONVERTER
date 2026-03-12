# Build Stage for Frontend
FROM node:18-alpine as build-frontend
WORKDIR /frontend
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

# Final Stage
FROM python:3.10-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    tesseract-ocr \
    wget \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Backend dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend code
COPY backend/ ./backend/

# Copy frontend build
COPY --from=build-frontend /frontend/dist ./static

# Environment variables
ENV PYTHONUNBUFFERED=1

# Startup command
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
