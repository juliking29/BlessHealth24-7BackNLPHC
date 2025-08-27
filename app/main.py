from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.infrastructure.router.nlp_router import router as nlp_router

# Lifespan manager para reemplazar los eventos deprecated
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup code
    print("🚀 Microservicio NLP-HC iniciado correctamente")
    
    yield
    
    # Shutdown code
    print("🛑 Microservicio NLP-HC detenido")

# Crear la aplicación FastAPI con lifespan moderno
app = FastAPI(
    title="Microservicio de Historias Clínicas (HC) con NLP",
    description="API para gestionar historias clínicas con análisis NLP.",
    version="1.0.0",
    lifespan=lifespan
)

# Middleware CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir las rutas del microservicio NLP
app.include_router(
    nlp_router,
    prefix="/api",
    tags=["NLP Historias Clínicas"]
)

# Endpoints básicos
@app.get("/health")
def health_check():
    return {
        "status": "ok", 
        "service": "historias_clinicas",
        "version": "1.0.0"
    }

@app.get("/ping")
def ping():
    return {"message": "pong"}

@app.get("/")
def root():
    return {
        "message": "Microservicio de Historias Clínicas con NLP",
        "version": "1.0.0",
        "endpoints": [
            "/health",
            "/ping",
            "/api/nlp/process-hc",
            "/api/nlp/health",
            "/api/nlp/process-text",
            "/docs"
        ]
    }