from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from pathlib import Path
import os
import logging
import ssl

from app.infrastructure.router.nlp_router import router as nlp_router

# ==========================================================
# 🔹 Configuración de logging
# ==========================================================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("nlp_service.log")
    ]
)

logger = logging.getLogger(__name__)

# ==========================================================
# 🔹 Cargar variables de entorno
# ==========================================================
env_path = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(dotenv_path=env_path)

# ==========================================================
# 🔹 Configuración SSL/HTTPS
# ==========================================================
def configurar_ssl():
    """Configura el contexto SSL para HTTPS"""
    certificate_dir = Path("certificate")
    cert_file = certificate_dir / "cert.pem"
    key_file = certificate_dir / "key.pem"
    
    if not cert_file.exists() or not key_file.exists():
        logger.warning("⚠️ No se encontraron certificados SSL. La aplicación correrá en HTTP.")
        return None
    
    try:
        ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ssl_context.load_cert_chain(cert_file, key_file)
        logger.info("🔐 SSL configurado correctamente para HTTPS")
        return ssl_context
    except Exception as e:
        logger.error(f"❌ Error cargando certificados SSL: {e}")
        return None

# ==========================================================
# 🔹 Gestor de ciclo de vida del microservicio
# ==========================================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 Microservicio NLP-HC iniciado correctamente")
    yield
    logger.info("🛑 Microservicio NLP-HC detenido correctamente")

# ==========================================================
# 🔹 Inicialización de la aplicación FastAPI
# ==========================================================
app = FastAPI(
    title="Microservicio de Historias Clínicas (HC) con NLP",
    description=(
        "API para procesar historias clínicas mediante técnicas de "
        "procesamiento de lenguaje natural (NLP) con extracción estructurada de información."
    ),
    version="2.0.0",
    lifespan=lifespan
)

# ==========================================================
# 🔹 Configuración del middleware CORS
# ==========================================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================================
# 🔹 Rutas básicas del microservicio
# ==========================================================
@app.get("/", tags=["General"])
def root() -> dict:
    ssl_status = "HTTPS" if configurar_ssl() else "HTTP"
    return {
        "message": f"🚀 Microservicio de Historias Clínicas con NLP activo ({ssl_status})",
        "version": "2.0.0",
        "environment": os.getenv("ENVIRONMENT", "development"),
        "ssl_secured": ssl_status == "HTTPS",
        "endpoints": [
            "/health",
            "/api/nlp/health",
            "/api/nlp/process",
            "/api/nlp/download-excel",
            "/docs"
        ],
    }

@app.get("/health", tags=["General"])
def health_check() -> dict:
    return {
        "status": "ok",
        "service": "historias_clinicas_nlp",
        "version": "2.0.0",
        "ssl_secured": configurar_ssl() is not None
    }

@app.get("/ping", tags=["General"])
def ping() -> dict:
    return {"message": "pong"}

# ==========================================================
# 🔹 Incluir el router del microservicio NLP
# ==========================================================
app.include_router(nlp_router)

# ==========================================================
# 🔹 Ejecución local con HTTPS
# ==========================================================
if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", 3001))
    ssl_context = configurar_ssl()
    
    if ssl_context:
        # Ejecutar con HTTPS
        logger.info(f"🔐 Iniciando servidor HTTPS en puerto {port}")
        uvicorn.run(
            "app.main:app",
            host="0.0.0.0",
            port=port,
            reload=True,
            ssl_certfile="certificate/cert.pem",
            ssl_keyfile="certificate/key.pem"
        )
    else:
        # Ejecutar con HTTP (fallback)
        logger.info(f"🌐 Iniciando servidor HTTP en puerto {port}")
        uvicorn.run(
            "app.main:app",
            host="0.0.0.0",
            port=port,
            reload=True
        )