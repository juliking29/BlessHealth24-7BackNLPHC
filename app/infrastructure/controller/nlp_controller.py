import os
import tempfile
import logging
from fastapi import UploadFile, HTTPException
from typing import Dict, Any, Optional

from app.infrastructure.pdf.pdf_reader import extract_text
from app.infrastructure.storage.azure_blob import download_file
from app.infrastructure.factory.nlp_factory import crear_usecase_procesar_hc

# Configurar logging
logger = logging.getLogger(__name__)

# Formatos soportados (basados en tu pdf_reader.py)
ALLOWED_EXTENSIONS = {'.pdf', '.html', '.htm', '.xml', '.png', '.jpg', '.jpeg', '.tif', '.tiff', '.txt'}

# Crear usecase una sola vez
usecase = crear_usecase_procesar_hc()

def validar_archivo(file: UploadFile) -> None:
    """Valida el tipo de archivo según las extensiones soportadas por pdf_reader"""
    # Verificar extensión
    file_extension = os.path.splitext(file.filename.lower())[1]
    if file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Formato no soportado: {file_extension}. Formatos permitidos: {', '.join(ALLOWED_EXTENSIONS)}"
        )

async def procesar_historia_controller(
    id_historia: int,
    id_paciente: int,
    documentUrl: Optional[str] = None,
    file: Optional[UploadFile] = None
) -> Dict[str, Any]:
    """
    Controlador que procesa la historia clínica.
    Puede recibir un archivo subido o una URL de Azure Blob.
    """
    tmp_file = None
    try:
        if file:
            # Validar archivo antes de procesar
            validar_archivo(file)
            
            # Procesar archivo subido
            file_extension = os.path.splitext(file.filename.lower())[1]
            tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=file_extension)
            content = await file.read()
            
            # Verificar que el archivo no esté vacío
            if len(content) == 0:
                raise HTTPException(status_code=400, detail="El archivo está vacío")
                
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
        
        # Extraer texto del archivo
        texto = extract_text(file_path)
        
        # Verificar que se extrajo texto
        if not texto or texto.strip() == "":
            raise HTTPException(
                status_code=400,
                detail="No se pudo extraer texto del documento. El archivo podría estar corrupto, protegido o ser una imagen sin texto."
            )
        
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
        
    except HTTPException:
        # Re-lanzar excepciones HTTP
        raise
    except Exception as e:
        # Limpiar archivo temporal en caso de error
        if tmp_file and os.path.exists(tmp_file.name):
            try:
                os.remove(tmp_file.name)
            except:
                pass
            
        logger.error(f"Error procesando historia clínica: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error procesando historia clínica: {str(e)}"
        )