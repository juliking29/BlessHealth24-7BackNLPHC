# tests/test_extractor.py
import pytest
import tempfile
import os
from reportlab.pdfgen import canvas
from app.infrastructure.pdf.pdf_reader import extract_text


def test_extract_text_from_pdf(tmp_path):
    """Validar extracción de texto desde PDF usando tu función actual"""
    pdf_file = tmp_path / "test_historia.pdf"

    # Crear PDF válido con reportlab
    c = canvas.Canvas(str(pdf_file))
    c.drawString(100, 750, "Historia clinica del paciente con alergias a penicilina")
    c.save()

    texto = extract_text(str(pdf_file))

    assert isinstance(texto, str)
    assert "Historia clinica" in texto
    assert "penicilina" in texto


def test_extract_text_from_txt():
    """Probar extracción de texto plano"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as tmp:
        tmp.write("HISTORIA CLINICA\nPaciente: Juan Pérez\nAlergias: Ninguna conocida\nMedicamentos: Ibuprofeno 400mg")
        tmp_path = tmp.name

    try:
        texto = extract_text(tmp_path)
        assert "HISTORIA CLINICA" in texto
        assert "Juan Pérez" in texto
        assert "Ibuprofeno" in texto
    finally:
        os.unlink(tmp_path)


def test_extract_text_unsupported_format():
    """Probar manejo de formatos no soportados"""
    with tempfile.NamedTemporaryFile(suffix='.xyz', delete=False) as tmp:
        tmp.write(b"contenido")
        tmp_path = tmp.name

    try:
        with pytest.raises(ValueError, match="Formato no soportado"):
            extract_text(tmp_path)
    finally:
        os.unlink(tmp_path)
