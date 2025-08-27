import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_ping():
    """Prueba básica para ver si el servicio levanta"""
    response = client.get("/ping")
    assert response.status_code == 200
    assert response.json() == {"message": "pong"}

def test_health_check():
    """Verificar que el health check funciona"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_root_endpoint():
    """Verificar endpoint raíz"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "endpoints" in data

def test_nonexistent_endpoint():
    """Verificar manejo de endpoints inexistentes"""
    response = client.get("/nonexistent")
    assert response.status_code == 404

def test_nlp_health_endpoint():
    """Verificar endpoint de salud del servicio NLP"""
    response = client.get("/api/nlp/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "nlp-processing"  # Corregido: nlp-service → nlp-processing

def test_process_text_endpoint():
    """Verificar endpoint de procesamiento de texto"""
    response = client.post(
        "/api/nlp/process-text",
        params={"text": "El paciente presenta dolor de cabeza"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "processed_text" in data  # Corregido: texto_procesado → processed_text
    assert data["status"] == "success"
    assert "entities" in data

# Comentar estos tests hasta que implementes autenticación JWT
# def test_obtener_historia_autenticado(monkeypatch):
#     """Probar que un usuario con JWT válido puede obtener su historia clínica"""
#     token = "Bearer faketoken"
#     response = client.get(
#         "/historias/1",  # Este endpoint no existe aún
#         headers={"Authorization": token}
#     )
#     assert response.status_code in [200, 401, 404]

# def test_crear_historia_no_autenticado():
#     """No debe permitir crear historia si no hay token"""
#     historia = {
#         "id_paciente": 1,
#         "tipo_sangre": "O+",
#         "alergias": "Polen",
#         "enfermedades_cronicas": "Asma"
#     }
#     response = client.post("/historias", json=historia)  # Endpoint no existe
#     assert response.status_code in [401, 404]