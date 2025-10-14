# tests/test_pdf.py
import sys
sys.path.append('.')

from app.infrastructure.pdf.pdf_reader import extract_text

def test_extract_text_from_pdf():
    """Probar extracción de texto desde un PDF real"""
    file_path = r"C:\DEV\flutter\Historia_Clinica_Juliana_Chavez_King_Extendida-1.pdf"

    texto = extract_text(file_path)

    assert isinstance(texto, str)
    assert len(texto) > 0   # que no esté vacío
    # Opcional: verifica que aparezca tu nombre en el texto
    assert "Juliana" in texto or "Chavez" in texto
