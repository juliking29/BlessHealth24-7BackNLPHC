import os
import logging
from app.domain.port.driver.nlp_service_port import NLPServicePort
from app.domain.entity.historia_clinica import HistoriaClinica
from .pipeline.pipeline_service import PipelineService

# Configurar logging general
logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

class NLPService(NLPServicePort):
    """
    Servicio que conecta la entidad HistoriaClinica con el pipeline NLP.
    Procesa el texto clínico, interpreta la información y actualiza
    solo los campos con valores válidos detectados.
    """

    def __init__(self, spacy_model_path: str | None = None):
        base_dir = os.path.join(os.path.dirname(__file__), "pipeline")
        negex_rules_path = os.path.join(base_dir, "negex_rules")
        catalogo_path = os.path.join(negex_rules_path, "secciones_catalogo.json")

        self.pipeline = PipelineService(
            negex_rules_dir=negex_rules_path,
            spacy_model_path=spacy_model_path,
            catalogo_path=catalogo_path
        )

        logger.info("✅ NLPService inicializado correctamente.")

    # -------------------------------------------------------------
    # Procesamiento principal de historia clínica
    # -------------------------------------------------------------
    def procesar_historia(self, historia: HistoriaClinica, texto: str) -> HistoriaClinica:
        """
        Ejecuta el pipeline NLP sobre el texto clínico y actualiza
        únicamente los campos con información válida.
        """
        if not texto or not texto.strip():
            logger.warning("⚠️ Texto vacío recibido. Se omite procesamiento NLP.")
            return historia

        try:
            logger.info(
                f"🧠 Procesando historia clínica ID={historia.id_historia}, "
                f"Paciente ID={historia.id_paciente}"
            )

            # Ejecutar el pipeline
            datos = self.pipeline.run(texto)

            if not datos:
                logger.warning("⚠️ El pipeline no devolvió resultados.")
                return historia

            # Helper interno: actualiza campo solo si hay valor real
            def actualizar(campo, valor):
                if valor is not None and str(valor).strip() != "":
                    setattr(historia, campo, valor)

            # Mapeo dinámico (solo actualiza si hay valor no nulo)
            actualizar("tipo_sangre", datos.get("tipoSangre"))
            actualizar("alergias", datos.get("alergias"))
            actualizar("enfermedades_cronicas", datos.get("enfermedadesCronicas"))
            actualizar("medicamentos_actuales", datos.get("medicamentos"))
            actualizar("actividad_fisica", datos.get("actividadFisica"))
            actualizar("alimentacion_diaria", datos.get("alimentacionDiaria"))
            actualizar("suenio", datos.get("suenio"))
            actualizar("sexualidad", datos.get("sexualidad"))
            actualizar("viajes", datos.get("viajes"))
            actualizar("alcohol", datos.get("alcohol"))
            actualizar("sustancias_psicoactivas", datos.get("sustanciasPsicoactivas"))
            actualizar("antecedentes_personales", datos.get("antecedentesPersonales"))
            actualizar("antecedentes_familiares", datos.get("antecedentesFamiliares"))
            actualizar("diagnosticos_principales", datos.get("diagnosticosPrincipales"))
            actualizar("diagnosticos_diferenciales", datos.get("diagnosticosDiferenciales"))
            actualizar("plan_manejo", datos.get("planManejo"))
            actualizar("conducta_tratamiento", datos.get("conductaTratamiento"))
            actualizar("remisiones", datos.get("remisiones"))
            actualizar("examenes_solicitados", datos.get("examenesSolicitados"))
            actualizar("educacion_paciente", datos.get("educacionPaciente"))
            actualizar("epicrisis", datos.get("epicrisis"))
            actualizar("observaciones", datos.get("observaciones"))

            logger.info(
                f"✅ Historia clínica ID={historia.id_historia} "
                f"procesada correctamente sin sobrescribir campos vacíos."
            )

        except Exception as e:
            logger.exception(
                f"❌ Error procesando historia ID={historia.id_historia}: {e}"
            )

        return historia
