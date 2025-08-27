import pytest
from app.application.nlp.text_extractor import extract_text_from_pdf, extract_text_from_image

def test_extract_text_from_pdf(tmp_path):
    """Validar extracción de texto desde PDF"""
    pdf_file = tmp_path / "sample.pdf"

    # Crear PDF de prueba con texto simple
    from reportlab.pdfgen import canvas
    c = canvas.Canvas(str(pdf_file))
    c.drawString(100, 750, "Texto de prueba en PDF")
    c.save()

    texto = extract_text_from_pdf(str(pdf_file))
    assert "Texto de prueba" in texto

def test_extract_text_from_image():
    """Validar extracción de texto desde imagen (OCR)"""
    img_path = "tests/resources/sample.png"  # imagen con texto
    texto = extract_text_from_image(img_path)
    assert isinstance(texto, str)
    assert len(texto) > 0
