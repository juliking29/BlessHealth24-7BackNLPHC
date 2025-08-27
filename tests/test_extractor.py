import pytest
import tempfile
import os
from app.infrastructure.pdf.pdf_reader import extract_text

def test_extract_text_from_pdf(tmp_path):
    """Validar extracción de texto desde PDF usando tu función actual"""
    # Crear PDF simple de prueba
    pdf_content = b"""%PDF-1.4
1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj
2 0 obj<</Type/Pages/Count 1/Kids[3 0 R]>>endobj
3 0 obj<</Type/Page/MediaBox[0 0 612 792]/Contents 4 0 R/Parent 2 0 R/Resources<</ProcSet[/PDF/Text]/Font<</F1 5 0 R>>>>endobj
4 0 obj<</Length 44>>stream
BT /F1 12 Tf 100 700 Td (Historia clinica del paciente con alergias a penicilina) Tj ET
endstream
endobj
5 0 obj<</Type/Font/Subtype/Type1/Name/F1/BaseFont/Helvetica>>endobj
xref
0 6
0000000000 65535 f
0000000009 00000 n
0000000074 00000 n
0000000120 00000 n
0000000265 00000 n
0000000370 00000 n
trailer<</Size 6/Root 1 0 R>>
startxref
420
%%EOF"""
    
    pdf_file = tmp_path / "test_historia.pdf"
    pdf_file.write_bytes(pdf_content)
    
    # Usar tu función actual
    texto = extract_text(str(pdf_file))
    
    assert isinstance(texto, str)
    assert len(texto.strip()) > 0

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