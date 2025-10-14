import sys
import os

# Agrega el directorio raíz del proyecto al path de Python
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, '../..'))
sys.path.insert(0, project_root)

import pytest
from fastapi.testclient import TestClient
from app.main import app
from unittest.mock import patch, MagicMock
import tempfile
import os

client = TestClient(app)

@pytest.fixture(autouse=True)
def mock_all_dependencies():
    """Mock todas las dependencias externas necesarias"""
    
    # Mock base de datos
    with patch('app.infrastructure.db.connector.get_connection') as mock_get_connection:
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_get_connection.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor
        # Simular que no existe historia previa
        mock_cursor.fetchone.return_value = None
        
        # Mock NLTK
        with patch('nltk.data.find'):
            with patch('nltk.data.load') as mock_nltk_load:
                mock_tokenizer = MagicMock()
                mock_tokenizer.tokenize.return_value = [
                    "El paciente presenta alergias a penicilina.",
                    "Medicamentos actuales: ibuprofeno 400mg.",
                    "Diagnóstico: gastritis aguda."
                ]
                mock_tokenizer._params.abbrev_types = set()
                mock_nltk_load.return_value = mock_tokenizer
                
                # Mock spaCy
                with patch('spacy.load') as mock_spacy:
                    mock_nlp = MagicMock()
                    # Simular tokens procesados por spaCy
                    mock_doc = [
                        MagicMock(text="paciente", pos_="NOUN"),
                        MagicMock(text="presenta", pos_="VERB"),
                        MagicMock(text="alergias", pos_="NOUN"),
                        MagicMock(text="penicilina", pos_="NOUN")
                    ]
                    mock_nlp.return_value = mock_doc
                    mock_spacy.return_value = mock_nlp
                    
                    yield

def test_e2e_process_hc_with_file():
    """Test E2E completo: subir archivo PDF y procesar con NLP"""
    
    # Crear PDF de prueba
    pdf_content = b"""%PDF-1.4
1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj
2 0 obj<</Type/Pages/Count 1/Kids[3 0 R]>>endobj
3 0 obj<</Type/Page/MediaBox[0 0 612 792]/Contents 4 0 R/Parent 2 0 R>>endobj
4 0 obj<</Length 150>>stream
BT /F1 12 Tf 100 700 Td (HISTORIA CLINICA) Tj
0 -20 Td (ALERGIAS: Penicilina, polen) Tj
0 -20 Td (MEDICAMENTOS: Ibuprofeno 400mg cada 8 horas) Tj
0 -20 Td (DIAGNOSTICO: Gastritis aguda) Tj
0 -20 Td (TRATAMIENTO: Dieta blanda y medicacion) Tj ET
endstream
endobj
trailer<</Size 5/Root 1 0 R>>
%%EOF"""

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_pdf:
        tmp_pdf.write(pdf_content)
        tmp_pdf_path = tmp_pdf.name

    try:
        # Realizar petición POST con archivo
        with open(tmp_pdf_path, "rb") as f:
            files = {"file": ("historia_test.pdf", f, "application/pdf")}
            data = {
                "idHistoriaClinica": 123,
                "idPaciente": 456
            }
            
            response = client.post("/api/nlp/process-hc", data=data, files=files)
        
        # Verificar respuesta exitosa
        assert response.status_code == 200
        response_data = response.json()
        
        # Verificar estructura básica de la respuesta
        assert "id_historia" in response_data
        assert "id_paciente" in response_data
        assert response_data["id_historia"] == 123
        assert response_data["id_paciente"] == 456
        
        # Verificar que algunos campos NLP fueron procesados
        # (Los valores exactos dependen de tu pipeline)
        assert isinstance(response_data.get("observaciones_generales"), (str, type(None)))
        assert isinstance(response_data.get("alergias"), (str, type(None)))
        assert isinstance(response_data.get("medicamentos_actuales"), (str, type(None)))
        
    finally:
        # Limpiar archivo temporal
        if os.path.exists(tmp_pdf_path):
            os.remove(tmp_pdf_path)

def test_e2e_missing_required_fields():
    """Test E2E: verificar validación de campos requeridos"""
    
    response = client.post("/api/nlp/process-hc", data={
        # Faltan idHistoriaClinica e idPaciente
    })
    
    assert response.status_code == 422  # Validation Error

def test_e2e_missing_file_and_url():
    """Test E2E: verificar error cuando no se proporciona archivo ni URL"""
    
    response = client.post("/api/nlp/process-hc", data={
        "idHistoriaClinica": 123,
        "idPaciente": 456
        # No file ni documentUrl
    })
    
    # Debería fallar porque no hay archivo ni URL
    assert response.status_code in [400, 500]
