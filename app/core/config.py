from pydantic import BaseSettings
class Settings(BaseSettings):
    # General
    APP_NAME: str = "Microservicio de Gestión de Historias Clínicas con NLP"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    PORT: int

    # Database (MySQL en Aiven)
    DB_HOST: str
    DB_USER: str
    DB_PASSWORD: str
    DB_NAME: str
    DB_PORT: int
    DB_SSL: bool = True   # Aiven requiere SSL

    # Azure Blob Storage
    AZURE_BLOB_CONN: str
    AZURE_BLOB_CONTAINER: str

    # JWT (agregado para seguridad/autenticación)
    SECRET_KEY: str = "supersecretkey"  # ⚠️ cámbialo en producción
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    class Config:
        env_file = ".env"


# Instancia global para usar en la app
settings = Settings()
