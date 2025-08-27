import os, pdfplumber
from bs4 import BeautifulSoup
from PIL import Image
import pytesseract

def extract_text(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".pdf":
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
        return text.strip()
    if ext in [".html", ".htm", ".xml"]:
        with open(file_path, 'r', encoding='utf-8') as f:
            return BeautifulSoup(f, 'lxml').get_text(separator=' ', strip=True)
    if ext in [".png", ".jpg", ".jpeg", ".tif", ".tiff"]:
        return pytesseract.image_to_string(Image.open(file_path), lang='spa').strip()
    if ext == ".txt":
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read().strip()
    raise ValueError(f"Formato no soportado: {ext}")
