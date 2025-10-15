import os
import tempfile
import logging
from fastapi import UploadFile, HTTPException
from typing import Dict, Any, Optional

from app.infrastructure.pdf.pdf_reader import extract_text
from app.infrastructure.storage.azure_blob import download_file
from app.infrastructure.factory.nlp_factory import crear_usecase_procesar_hc
from app.infrastructure.excel.excel_generator import generar_excel as generar_excel_func

# Configurar logging
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

# Extensiones soportadas por el lector PDF
ALLOWED_EXTENSIONS = {
    ".pdf", ".html", ".htm", ".xml", ".png", ".jpg", ".jpeg", ".tif", ".tiff", ".txt"
}

# Crear usecase solo una vez
usecase = crear_usecase_procesar_hc()

def validar_archivo(file: UploadFile) -> None:
    """Valida la extensión del archivo cargado."""
    ext = os.path.splitext(file.filename.lower())[1]
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Formato no soportado: {ext}. "
                   f"Formatos permitidos: {', '.join(ALLOWED_EXTENSIONS)}"
        )

def historia_clinica_a_dict(historia_clinica) -> Dict[str, Any]:
    """Convierte un objeto HistoriaClinica a diccionario para la respuesta JSON."""
    if hasattr(historia_clinica, '__dict__'):
        # Si es un objeto con __dict__
        result = historia_clinica.__dict__.copy()
    else:
        # Si es un dataclass u otro tipo
        result = {}
        for field in [
            'id_historia', 'id_paciente', 'tipo_sangre', 'alergias', 
            'enfermedades_cronicas', 'medicamentos_actuales', 'actividad_fisica',
            'alimentacion_diaria', 'suenio', 'sexualidad', 'viajes', 'alcohol',
            'sustancias_psicoactivas', 'antecedentes_personales', 'antecedentes_familiares',
            'diagnosticos_principales', 'diagnosticos_diferenciales', 'plan_manejo',
            'conducta_tratamiento', 'remisiones', 'examenes_solicitados', 
            'educacion_paciente', 'epicrisis', 'observaciones', 'fecha_creacion',
            'fecha_ultima_actualizacion'
        ]:
            if hasattr(historia_clinica, field):
                result[field] = getattr(historia_clinica, field)
    
    # Convertir datetime a string para JSON
    for field in ['fecha_creacion', 'fecha_ultima_actualizacion']:
        if field in result and result[field] is not None:
            result[field] = result[field].isoformat() if hasattr(result[field], 'isoformat') else str(result[field])
    
    return result

async def procesar_historia_controller(
    id_historia: int,
    id_paciente: int,
    documentUrl: Optional[str] = None,
    file: Optional[UploadFile] = None,
    generar_excel_flag: bool = False
) -> Dict[str, Any]:
    """
    Controlador principal:
    - Recibe archivo o URL del documento clínico.
    - Extrae texto y lo procesa con NLP.
    - Opcionalmente genera Excel con resultados.
    """
    tmp_file = None
    excel_path = None
    
    try:
        # ----------------------------
        # 1️⃣ Obtener el archivo físico
        # ----------------------------
        if file:
            validar_archivo(file)
            ext = os.path.splitext(file.filename.lower())[1]
            tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=ext)
            content = await file.read()

            if len(content) == 0:
                raise HTTPException(status_code=400, detail="El archivo está vacío.")

            tmp_file.write(content)
            tmp_file.close()
            file_path = tmp_file.name
            logger.info(f"📄 Archivo cargado: {file.filename}")

        elif documentUrl:
            logger.info(f"📄 Descargando archivo desde URL: {documentUrl}")
            tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
            blob_name = documentUrl.split("/")[-1]
            download_file(blob_name, tmp_file.name)
            file_path = tmp_file.name

        else:
            # Si no hay archivo ni URL, usar texto vacío para procesar solo con datos existentes
            logger.info("ℹ️ No se proporcionó archivo ni URL, procesando solo con datos existentes")
            texto = ""
            
            # Procesar con NLP usando texto vacío
            historia_procesada = usecase.ejecutar(id_historia, id_paciente, texto)
            logger.info(f"✅ Historia clínica {id_historia} procesada correctamente con NLP (sin archivo).")

            # Convertir a diccionario para la respuesta
            resultado_dict = historia_clinica_a_dict(historia_procesada)

            # Generar Excel si se solicita
            if generar_excel_flag:
                try:
                    excel_path = generar_excel_func(resultado_dict)  # Pasar el diccionario
                    logger.info(f"📊 Excel generado exitosamente: {excel_path}")
                except Exception as e:
                    logger.error(f"⚠️ Error generando Excel: {e}")
                    excel_path = None

            resultado_final = {
                "success": True,
                "id_historia": id_historia,
                "id_paciente": id_paciente,
                "resultado": resultado_dict,  # Usar el diccionario
                "excel_generado": generar_excel_flag,
                "excel_path": excel_path,
                "procesado_sin_archivo": True
            }

            return resultado_final

        # ----------------------------
        # 2️⃣ Extraer texto
        # ----------------------------
        logger.info(f"🔍 Extrayendo texto del archivo: {file_path}")
        texto = extract_text(file_path)
        if not texto or not texto.strip():
            raise HTTPException(
                status_code=400,
                detail="No se pudo extraer texto del documento. Puede ser una imagen sin OCR."
            )

        logger.info(f"📝 Texto extraído ({len(texto)} caracteres)")

        # ----------------------------
        # 3️⃣ Procesar con NLP
        # ----------------------------
        historia_procesada = usecase.ejecutar(id_historia, id_paciente, texto)
        logger.info(f"✅ Historia clínica {id_historia} procesada correctamente con NLP.")

        # Convertir a diccionario para la respuesta
        resultado_dict = historia_clinica_a_dict(historia_procesada)

        # ----------------------------
        # 4️⃣ Generar Excel si se solicita
        # ----------------------------
        if generar_excel_flag:
            try:
                excel_path = generar_excel_func(resultado_dict)  # Pasar el diccionario
                logger.info(f"📊 Excel generado exitosamente: {excel_path}")
            except Exception as e:
                logger.error(f"⚠️ Error generando Excel: {e}")
                excel_path = None

        resultado_final = {
            "success": True,
            "id_historia": id_historia,
            "id_paciente": id_paciente,
            "resultado": resultado_dict,  # Usar el diccionario
            "excel_generado": generar_excel_flag,
            "excel_path": excel_path,
            "procesado_sin_archivo": False
        }

        return resultado_final

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error procesando historia clínica: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error procesando historia clínica: {str(e)}")
    finally:
        if tmp_file and os.path.exists(tmp_file.name):
            try:
                os.remove(tmp_file.name)
                logger.info(f"🧹 Archivo temporal eliminado: {tmp_file.name}")
            except Exception as e:
                logger.warning(f"⚠️ No se pudo eliminar archivo temporal: {e}")