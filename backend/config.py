import os
from dotenv import load_dotenv

load_dotenv(override=True)

class Config:
    # --- MongoDB ---
    MONGO_URI = os.getenv("MONGO_URI", "mongodb+srv://<user>:<pass>@cluster.mongodb.net/fat_exam_db")
    DB_NAME = os.getenv("DB_NAME", "fat_exam_db")

    # --- JWT ---
    JWT_SECRET = os.getenv("JWT_SECRET", "your-super-secret-jwt-key-change-in-production")
    JWT_EXPIRY_HOURS = int(os.getenv("JWT_EXPIRY_HOURS", 8))

    # --- Email / OTP ---
    SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
    SMTP_USER = os.getenv("SMTP_USER", "your-email@gmail.com")
    SMTP_PASS = os.getenv("SMTP_PASS", "your-app-password")
    OTP_EXPIRY_MINUTES = int(os.getenv("OTP_EXPIRY_MINUTES", 10))

    # --- File Uploads ---
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50 MB
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "pdf"}

    # --- OCR (Tesseract) ---
    # On cloud server, set this to the Tesseract binary path if not in PATH
    TESSERACT_CMD = os.getenv("TESSERACT_CMD", "tesseract")
    
    # --- PDF Processing (Poppler) ---
    POPPLER_PATH = os.path.join(os.path.dirname(__file__), "bin", "poppler-24.08.0", "Library", "bin")


    # --- App ---
    DEBUG = os.getenv("FLASK_DEBUG", "true").lower() == "true"
    SECRET_KEY = os.getenv("SECRET_KEY", "flask-session-secret-change-me")
