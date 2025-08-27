from app.application.usecase.procesar_hc_usecase import ProcesarHistoriaClinicaUseCase
from app.infrastructure.repository.historia_repository import HistoriaRepository
from app.application.service.nlp_service import NLPService # Importa el NLPService real

def crear_usecase_procesar_hc() -> ProcesarHistoriaClinicaUseCase:
    repository = HistoriaRepository()
    nlp_service = NLPService() # Usa la implementación real del NLPService
    return ProcesarHistoriaClinicaUseCase(repository, nlp_service)