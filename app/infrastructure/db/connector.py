import mysql.connector
import os
import ssl

def get_connection():
    """
    Crea una conexión MySQL con soporte para Aiven (SSL)
    """
    ssl_disabled = os.getenv("DB_SSL", "true").lower() != "true"

    conn_params = {
        "host": os.getenv("DB_HOST"),
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD"),
        "database": os.getenv("DB_NAME"),
        "port": int(os.getenv("DB_PORT", 3306)),
        "ssl_disabled": ssl_disabled
    }

    return mysql.connector.connect(**conn_params)
