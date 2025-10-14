from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from pathlib import Path
import os

from app.infrastructure.router.nlp_router import router as nlp_router

# ==========================================================
# 🔹 Cargar variables de entorno
# ==========================================================
env_path = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(dotenv_path=env_path)

# ==========================================================
# 🔹 Gestor de ciclo de vida del microservicio
# ==========================================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 Microservicio NLP-HC iniciado correctamente")
    yield
    print("🛑 Microservicio NLP-HC detenido correctamente")

# ==========================================================
# 🔹 Inicialización de la aplicación FastAPI
# ==========================================================
app = FastAPI(
    title="Microservicio de Historias Clínicas (HC) con NLP",
    description=(
        "API para procesar historias clínicas mediante técnicas de "
        "procesamiento de lenguaje natural (NLP) con extracción estructurada de información."
    ),
    version="1.0.0",
    lifespan=lifespan
)

# ==========================================================
# 🔹 Configuración del middleware CORS
# ==========================================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, restringir dominios permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================================
# 🔹 Rutas básicas del microservicio
# ==========================================================
@app.get("/", tags=["General"])
def root() -> dict:
    """
    Endpoint raíz que muestra información general del servicio.
    """
    return {
        "message": "🚀 Microservicio de Historias Clínicas con NLP activo",
        "version": "1.0.0",
        "environment": os.getenv("ENVIRONMENT", "development"),
        "endpoints": [
            "/health",
            "/ping",
            "/api/nlp/process",
            "/api/nlp/health",
            "/api/nlp/process-text",
            "/docs",
            "/redoc"
        ],
    }

@app.get("/health", tags=["General"])
def health_check() -> dict:
    """
    Verificación general de salud del servicio.
    """
    return {
        "status": "ok",
        "service": "historias_clinicas_nlp",
        "version": "1.0.0",
    }

@app.get("/ping", tags=["General"])
def ping() -> dict:
    """
    Endpoint simple de ping para pruebas de conectividad.
    """
    return {"message": "pong"}

# ==========================================================
# 🔹 Incluir el router del microservicio NLP
# ==========================================================
app.include_router(
    nlp_router,
    prefix="/api",
    tags=["NLP Historias Clínicas"]
)

# ==========================================================
# 🔹 Ejecución local (solo cuando se corre directamente)
# ==========================================================
if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=True)