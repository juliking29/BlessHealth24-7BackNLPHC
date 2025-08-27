from fastapi import Depends
from app.core.security import verificar_token
from app.infrastructure.db.connector import get_connection

def get_db():
    """
    Genera una conexión a la base de datos.
    Se usa en los repositorios/servicios que necesiten interactuar con MySQL (Aiven).
    """
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()

def get_current_user(payload: dict = Depends(verificar_token)):
    """
    Retorna el usuario autenticado a partir del token JWT validado.
    El payload viene desde security.py
    """
    return payload
