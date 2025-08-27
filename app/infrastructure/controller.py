import os
import tempfile
from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import Dict, Any, Optional
import logging

from app.infrastructure.pdf.pdf_reader import extract_text
from app.infrastructure.storage.azure_blob import download_file
from app.infrastructure.factory.nlp_factory import crear_usecase_procesar_hc

# Configurar logging
logger = logging.getLogger(__name__)

# Crear el router
nlp_router = APIRouter(
    prefix="/nlp",
    tags=["nlp"],
    responses={404: {"description": "Not found"}},
)

# Crear usecase una sola vez
usecase = crear_usecase_procesar_hc()

@nlp_router.post("/process-hc")
async def procesar_historia_controller(
    id_historia: int,
    id_paciente: int,
    documentUrl: Optional[str] = None,
    file: Optional[UploadFile] = File(None)
) -> Dict[str, Any]:
    """
    Controlador que procesa la historia clínica.
    Puede recibir un archivo subido o una URL de Azure Blob.
    """
    try:
        # Crear archivo temporal
        tmp_file = None
        
        if file:
            # Procesar archivo subido
            tmp_file = tempfile.NamedTemporaryFile(delete=False)
            content = await file.read()
            tmp_file.write(content)
            tmp_file.close()
            file_path = tmp_file.name
            
        elif documentUrl:
            # Descargar desde Azure Blob
            tmp_file = tempfile.NamedTemporaryFile(delete=False)
            blob_name = documentUrl.split("/")[-1]
            download_file(blob_name, tmp_file.name)
            file_path = tmp_file.name
            
        else:
            raise HTTPException(
                status_code=400,
                detail="Debe proporcionar un archivo o una URL de documento"
            )
        
        # Extraer texto del PDF
        texto = extract_text(file_path)
        
        # Ejecutar caso de uso de procesamiento NLP
        historia_procesada = usecase.ejecutar(id_historia, id_paciente, texto)
        
        # Limpiar archivo temporal
        if tmp_file and os.path.exists(tmp_file.name):
            os.remove(tmp_file.name)
        
        return {
            "success": True,
            "id_historia": id_historia,
            "id_paciente": id_paciente,
            "resultado": historia_procesada
        }
        
    except Exception as e:
        # Limpiar archivo temporal en caso de error
        if tmp_file and os.path.exists(tmp_file.name):
            os.remove(tmp_file.name)
            
        logger.error(f"Error procesando historia clínica: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error procesando historia clínica: {str(e)}"
        )

@nlp_router.get("/health")
async def health_check() -> Dict[str, str]:
    """
    Endpoint de salud del servicio NLP
    """
    return {
        "status": "healthy",
        "service": "nlp-service",
        "version": "1.0.0"
    }

@nlp_router.post("/process-text")
async def process_text(text: str) -> Dict[str, Any]:
    """
    Procesa texto directamente sin archivo
    """
    try:
        # Para testing o procesamiento directo de texto
        resultado = {
            "texto_procesado": len(text),
            "entidades": [],  # Aquí irían las entidades extraídas
            "resumen": "Texto procesado exitosamente"
        }
        return resultado
        
    except Exception as e:
        logger.error(f"Error procesando texto: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error procesando texto: {str(e)}"
        )