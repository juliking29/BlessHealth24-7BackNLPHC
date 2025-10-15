import os
import logging
import httpx
import tempfile
from fastapi import APIRouter, UploadFile, HTTPException, Form, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any
import json

from app.infrastructure.controller.nlp_controller import procesar_historia_controller

# Logger
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# Crear el router
router = APIRouter(prefix="/api/nlp", tags=["NLP Historias Clínicas"])

# SOLUCIÓN: Usar archivo de persistencia en lugar de variable global
EXCEL_TRACKER_FILE = os.path.join(tempfile.gettempdir(), "ultimo_excel_generated.txt")

# ---------------------- MODELOS ---------------------- #
class TextRequest(BaseModel):
    text: str

class ProcessResponse(BaseModel):
    status: str
    id_historia: int
    id_paciente: int
    historia_clinica_externa: bool
    excel_generado: bool
    excel_path: Optional[str]
    resultado: Dict[str, Any]
    mensaje: str

# ---------------------- FUNCIONES DE PERSISTENCIA ---------------------- #
def guardar_ultimo_excel(path: str):
    """Guarda la ruta del último Excel generado en un archivo"""
    try:
        with open(EXCEL_TRACKER_FILE, 'w', encoding='utf-8') as f:
            f.write(path)
        logger.info(f"💾 Ruta de Excel guardada: {path}")
    except Exception as e:
        logger.error(f"❌ Error guardando ruta de Excel: {e}")

def obtener_ultimo_excel() -> Optional[str]:
    """Obtiene la ruta del último Excel generado"""
    try:
        if os.path.exists(EXCEL_TRACKER_FILE):
            with open(EXCEL_TRACKER_FILE, 'r', encoding='utf-8') as f:
                path = f.read().strip()
            if os.path.exists(path):
                return path
    except Exception as e:
        logger.error(f"❌ Error leyendo ruta de Excel: {e}")
    return None

# ---------------------- HEALTH ---------------------- #
@router.get("/health")
async def nlp_health_check():
    return {
        "status": "healthy",
        "service": "NLP-HC_SERVICE",
        "version": "2.0.0"
    }

# ---------------------- TEXT TEST ---------------------- #
@router.post("/process-text")
async def process_text(request: TextRequest):
    try:
        text = request.text
        return {
            "status": "success",
            "processed_text": f"Texto procesado correctamente.",
            "preview": text[:250]
        }
    except Exception as e:
        logger.error(f"Error processing text: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing text: {str(e)}")

# ---------------------- OBTENER HISTORIA CLÍNICA ---------------------- #
async def obtener_historia_clinica(id_paciente: int):
    """
    Consulta historia clínica en el microservicio de procesos médicos.
    """
    url = f"https://blesshealth24-7-backprocesosmedicos-1.onrender.com/api/historias-clinicas/paciente/{id_paciente}"
    
    # Configurar timeout más corto
    timeout = httpx.Timeout(10.0, connect=5.0)
    
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            logger.info(f"🧾 Consultando historia clínica del paciente {id_paciente} en {url}")
            response = await client.get(url)
            response.raise_for_status()
            data = response.json()
            logger.info(f"✅ Historia clínica obtenida exitosamente para paciente {id_paciente}")
            return data
    except httpx.TimeoutException:
        logger.warning(f"⏰ Timeout al consultar historia clínica para paciente {id_paciente}")
        return None
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            logger.warning(f"📭 No se encontró historia clínica para paciente {id_paciente}")
        else:
            logger.error(f"HTTP Error {e.response.status_code}: {e.response.text}")
        return None
    except httpx.RequestError as e:
        logger.warning(f"🔌 Error de conexión con microservicio de historias clínicas: {e}")
        return None
    except Exception as e:
        logger.warning(f"❌ Error inesperado al obtener historia clínica: {e}")
        return None

# ---------------------- NLP PRINCIPAL CON EXCEL ---------------------- #
@router.post("/process", response_model=ProcessResponse)
async def process_historia_clinica(
    idHistoriaClinica: int = Form(...),
    idPaciente: int = Form(...),
    documentUrl: Optional[str] = Form(None),
    file: Optional[UploadFile] = None,
    generar_excel: bool = Form(False)
):
    """
    Procesa una historia clínica y devuelve el resultado NLP.
    Opcionalmente genera y devuelve path de Excel.
    """
    try:
        logger.info(f"🚀 Iniciando procesamiento - Historia: {idHistoriaClinica}, Paciente: {idPaciente}")
        
        # Intentar obtener historia clínica, pero continuar si falla
        historia_clinica_externa = await obtener_historia_clinica(idPaciente)
        
        if not historia_clinica_externa:
            logger.warning(f"⚠️ No se pudo obtener historia clínica externa para paciente {idPaciente}, continuando solo con archivo proporcionado")

        # Verificar que se proporcione al menos un archivo o URL
        if not file and not documentUrl:
            logger.info("ℹ️ No se proporcionó archivo ni URL, procesando con datos mínimos")

        # Procesar con NLP
        resultado_procesamiento = await procesar_historia_controller(
            id_historia=idHistoriaClinica,
            id_paciente=idPaciente,
            documentUrl=documentUrl,
            file=file,
            generar_excel_flag=generar_excel
        )

        # SOLUCIÓN: Guardar path del Excel usando persistencia en archivo
        excel_path = resultado_procesamiento.get("excel_path")
        if generar_excel and excel_path and os.path.exists(excel_path):
            guardar_ultimo_excel(excel_path)
            logger.info(f"💾 Excel guardado para descarga: {excel_path}")
        else:
            logger.warning("📭 No se pudo generar el Excel o la ruta no es válida")

        # Determinar mensaje según lo procesado
        if resultado_procesamiento.get("procesado_sin_archivo", False):
            mensaje = "Procesado con datos existentes (sin archivo adjunto)"
        elif not file and not documentUrl:
            mensaje = "Procesado sin archivo ni URL proporcionados"
        else:
            mensaje = "Procesado exitosamente con archivo adjunto"

        response_data = ProcessResponse(
            status="success",
            id_historia=idHistoriaClinica,
            id_paciente=idPaciente,
            historia_clinica_externa=bool(historia_clinica_externa),
            excel_generado=generar_excel,
            excel_path=excel_path,
            resultado=resultado_procesamiento.get("resultado", {}),
            mensaje=mensaje
        )

        logger.info(f"✅ Procesamiento completado exitosamente para historia {idHistoriaClinica}")
        return response_data

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error general en process_historia_clinica: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error procesando historia clínica: {str(e)}")

# ---------------------- DESCARGAR EXCEL (SOLUCIÓN DEFINITIVA) ---------------------- #
@router.get("/download-excel")
async def descargar_excel():
    """
    Descarga el último archivo Excel generado.
    SOLUCIÓN: Usar persistencia en archivo y FileResponse correctamente configurado
    """
    excel_path = obtener_ultimo_excel()
    
    if not excel_path:
        raise HTTPException(
            status_code=404, 
            detail="No se ha generado ningún archivo Excel recientemente. Primero ejecute POST /api/nlp/process con 'generar_excel': true"
        )
    
    if not os.path.exists(excel_path):
        raise HTTPException(
            status_code=410,  # 410 Gone
            detail="El archivo Excel ha expirado o fue eliminado. Genere uno nuevo ejecutando POST /api/nlp/process con 'generar_excel': true"
        )
    
    filename = os.path.basename(excel_path)
    file_size = os.path.getsize(excel_path)
    
    logger.info(f"📥 Descargando Excel: {filename} ({file_size} bytes)")
    
    # SOLUCIÓN: FileResponse con configuración específica para Excel
    return FileResponse(
        path=excel_path,
        filename=filename,
        media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        headers={
            'Content-Disposition': f'attachment; filename="{filename}"',
            'Cache-Control': 'no-cache'
        }
    )

# ---------------------- DESCARGAR EXCEL (ALTERNATIVA - MÁS ROBUSTA) ---------------------- #
@router.get("/download-excel-alt")
async def descargar_excel_alternativo():
    """
    Alternativa más robusta para descargar Excel.
    Usa Response directo en lugar de FileResponse.
    """
    excel_path = obtener_ultimo_excel()
    
    if not excel_path or not os.path.exists(excel_path):
        raise HTTPException(status_code=404, detail="Excel no disponible")
    
    filename = os.path.basename(excel_path)
    
    # Leer el archivo como bytes
    with open(excel_path, 'rb') as file:
        file_content = file.read()
    
    logger.info(f"📥 Descargando Excel (alternativo): {filename} ({len(file_content)} bytes)")
    
    # SOLUCIÓN ALTERNATIVA: Response directo con headers específicos
    return Response(
        content=file_content,
        media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        headers={
            'Content-Disposition': f'attachment; filename="{filename}"',
            'Content-Length': str(len(file_content)),
            'Cache-Control': 'no-cache, no-store, must-revalidate',
            'Pragma': 'no-cache',
            'Expires': '0'
        }
    )

# ---------------------- LISTAR ARCHIVOS TEMPORALES ---------------------- #
@router.get("/temp-files")
async def list_temp_files():
    """
    Endpoint de desarrollo para listar archivos temporales.
    """
    temp_dir = tempfile.gettempdir()
    files = []
    
    for filename in os.listdir(temp_dir):
        if filename.startswith("historia_clinica_") and filename.endswith(".xlsx"):
            file_path = os.path.join(temp_dir, filename)
            files.append({
                "name": filename,
                "path": file_path,
                "size": os.path.getsize(file_path),
                "exists": os.path.exists(file_path),
                "last_modified": os.path.getmtime(file_path) if os.path.exists(file_path) else None
            })
    
    ultimo_excel = obtener_ultimo_excel()
    
    return {
        "temp_dir": temp_dir,
        "current_excel": ultimo_excel,
        "current_exists": os.path.exists(ultimo_excel) if ultimo_excel else False,
        "files_count": len(files),
        "files": files
    }

# ---------------------- VERIFICAR ESTADO ---------------------- #
@router.get("/excel-status")
async def excel_status():
    """
    Verifica el estado del último Excel generado.
    """
    excel_path = obtener_ultimo_excel()
    
    if not excel_path:
        return {
            "status": "not_found",
            "message": "No hay Excel disponible",
            "solution": "Ejecute POST /api/nlp/process con 'generar_excel': true"
        }
    
    exists = os.path.exists(excel_path)
    info = {
        "status": "available" if exists else "expired",
        "path": excel_path,
        "filename": os.path.basename(excel_path),
        "exists": exists,
        "tracker_file": EXCEL_TRACKER_FILE,
        "tracker_exists": os.path.exists(EXCEL_TRACKER_FILE)
    }
    
    if exists:
        info.update({
            "size_bytes": os.path.getsize(excel_path),
            "size_mb": round(os.path.getsize(excel_path) / (1024 * 1024), 2),
            "last_modified": os.path.getmtime(excel_path)
        })
    
    return info