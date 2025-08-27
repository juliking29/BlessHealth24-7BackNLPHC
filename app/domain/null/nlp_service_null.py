from app.domain.port.driver.nlp_service_port import NLPServicePort
from app.domain.entity.historia_clinica import HistoriaClinica

class NLPServiceNull(NLPServicePort):
    def procesar_historia(self, historia: HistoriaClinica, texto: str) -> HistoriaClinica:
        historia.observaciones_generales = "Simulación de análisis NLP"
        historia.medicamentos_actuales = "ibuprofeno"
        historia.alergias = "penicilina"
        return historia

