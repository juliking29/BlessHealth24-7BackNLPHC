from app.domain.port.driven.repository_port import RepositoryPort
from app.domain.port.driver.nlp_service_port import NLPServicePort
from app.domain.entity.historia_clinica import HistoriaClinica

class ProcesarHistoriaClinicaUseCase:
    def __init__(self, repository: RepositoryPort, nlp_service: NLPServicePort):
        self.repository = repository
        self.nlp_service = nlp_service

    def ejecutar(self, id_historia: int, id_paciente: int, texto: str) -> HistoriaClinica:
        try:
            historia = self.repository.obtener_historia(id_historia)
        except Exception:
            # si no existe, crea mínima
            historia = HistoriaClinica(id_historia=id_historia, id_paciente=id_paciente)

        historia = self.nlp_service.procesar_historia(historia, texto)
        self.repository.guardar_historia(historia)
        return historia
