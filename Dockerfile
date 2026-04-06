FROM python:3.10-slim

# Install system dependencies for Tesseract and PDF2Image
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-eng \
    poppler-utils \
    libgl1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download required NLTK and Spacy models
RUN python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')" || true
RUN python -m spacy download en_core_web_sm || true

# Copy application files
COPY backend/ ./backend/
COPY frontend/ ./frontend/

# Set working directory to backend where app.py lives
WORKDIR /app/backend

# Expose default Flask port
EXPOSE 5000

# Start server
CMD ["python", "app.py"]
