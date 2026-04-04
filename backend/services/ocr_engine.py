"""
OCR Engine — Tesseract-based text extraction.
Handles JPEG/PNG images and multi-page PDFs (via pdf2image).
"""
import os
import pytesseract
from PIL import Image
from pdf2image import convert_from_path
from config import Config

# Override tesseract command path if configured
if Config.TESSERACT_CMD != "tesseract":
    pytesseract.pytesseract.tesseract_cmd = Config.TESSERACT_CMD

# Tesseract config — OEM 3 = LSTM, PSM 4 = Assume a single column of text of variable sizes
TESS_CONFIG = "--oem 3 --psm 4"


def _extract_from_image(image: Image.Image) -> str:
    """Run Tesseract on a single PIL Image and return cleaned text."""
    text = pytesseract.image_to_string(image, config=TESS_CONFIG)
    return text.strip()


def extract_text(file_path: str) -> str:
    """
    Extract all text from a file (image or PDF).
    Returns concatenated text from all pages.
    Raises FileNotFoundError if path is invalid.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        pages = convert_from_path(file_path, dpi=300, poppler_path=Config.POPPLER_PATH)
        texts = [_extract_from_image(page) for page in pages]
        return "\n\n".join(texts)

    elif ext in (".jpg", ".jpeg", ".png", ".bmp", ".tiff"):
        img = Image.open(file_path)
        return _extract_from_image(img)

    else:
        raise ValueError(f"Unsupported file type: {ext}")
