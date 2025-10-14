import mysql.connector
import os
import pathlib
from dotenv import load_dotenv

# Cargar variables desde .env
project_root = pathlib.Path(__file__).resolve().parents[3]
load_dotenv(project_root / ".env")

# Bandera global para log único
_connection_logged_ok = False
_connection_logged_fail = False


def get_connection():
    """
    Establece conexión segura con MySQL (Aiven) usando SSL,
    sin necesidad de archivo ca.pem.
    Solo imprime una vez los mensajes informativos.
    """
    global _connection_logged_ok, _connection_logged_fail

    host = os.getenv("DB_HOST")
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")
    database = os.getenv("DB_NAME")
    port = int(os.getenv("DB_PORT", 3306))

    try:
        conn = mysql.connector.connect(
            host=host,
            user=user,
            password=password,
            database=database,
            port=port,
            ssl_disabled=False,       # SSL habilitado
            ssl_verify_cert=False     # Sin ca.pem
        )

        if not _connection_logged_ok:
            print(f"[INFO] ✅ Conexión establecida correctamente con MySQL (Aiven) → {host}:{port}")
            _connection_logged_ok = True

        return conn

    except mysql.connector.Error as err:
        if not _connection_logged_fail:
            print(f"❌ Error al conectar con MySQL: {err}")
            _connection_logged_fail = True
        return None
