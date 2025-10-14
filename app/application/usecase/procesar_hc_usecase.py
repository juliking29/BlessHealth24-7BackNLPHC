import logging
from app.domain.port.driven.repository_port import RepositoryPort
from app.domain.port.driver.nlp_service_port import NLPServicePort
from app.domain.entity.historia_clinica import HistoriaClinica

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

class ProcesarHistoriaClinicaUseCase:
    """
    Caso de uso: procesa una historia clínica con NLP y guarda los resultados
    en la tabla HISTORIAS_CLINICAS_NLP (sin modificar la historia original).
    """
    def __init__(self, repository: RepositoryPort, nlp_service: NLPServicePort):
        self.repository = repository
        self.nlp_service = nlp_service

    def ejecutar(self, id_historia: int, id_paciente: int, texto: str) -> HistoriaClinica:
        logger.info(f"⚙️ Iniciando procesamiento NLP para HistoriaClinica ID={id_historia}, Paciente ID={id_paciente}")

        # 1️⃣ Obtener la historia base desde la tabla HISTORIAS_CLINICAS
        try:
            historia = self.repository.obtener_historia(id_historia)
            logger.info(f"✅ Historia clínica original encontrada (ID={id_historia})")
        except Exception:
            # Si no existe, se crea una historia vacía (sin afectar la BD original)
            logger.warning(f"⚠️ No se encontró historia con ID={id_historia}, creando objeto temporal.")
            historia = HistoriaClinica(id_historia=id_historia, id_paciente=id_paciente)

        # 2️⃣ Procesar el texto clínico con el servicio NLP
        historia_procesada = self.nlp_service.procesar_historia(historia, texto)

        # 3️⃣ Guardar resultados NLP en HISTORIAS_CLINICAS_NLP
        try:
            self.repository.guardar_resultado_nlp(historia_procesada)
            logger.info(f"💾 Resultados NLP almacenados correctamente en HISTORIAS_CLINICAS_NLP (IDHistoria={id_historia})")
        except Exception as e:
            logger.exception(f"❌ Error al guardar resultado NLP: {e}")
            raise

        return historia_procesada
