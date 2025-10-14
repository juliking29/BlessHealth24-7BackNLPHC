from app.infrastructure.pdf.pdf_reader import extract_text as extract_text_from_pdf
# Para imágenes, necesitarías implementar OCR o mockear el test

def test_extract_text_from_pdf(tmp_path):
    """Validar extracción de texto desde PDF"""
    pdf_file = tmp_path / "sample.pdf"

    from reportlab.pdfgen import canvas
    c = canvas.Canvas(str(pdf_file))
    c.drawString(100, 750, "Texto de prueba en PDF")
    c.save()

    texto = extract_text_from_pdf(str(pdf_file))
    assert "Texto de prueba" in texto

def test_extract_text_from_image():
    """Validar extracción de texto desde imagen (OCR)"""
    # Este test fallará hasta que implementes OCR
    # Puedes marcarlo como skip temporalmente
    import pytest
    pytest.skip("OCR no implementado aún")