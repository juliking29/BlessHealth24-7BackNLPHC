from abc import ABC, abstractmethod
from app.domain.entity.historia_clinica import HistoriaClinica

class NLPServicePort(ABC):
    """
    Puerto que define la interfaz para procesar historias clínicas.
    Lo implementa la capa de aplicación (service/nlp_service.py).
    """
    
    @abstractmethod
    def procesar_historia(self, historia: HistoriaClinica, texto: str) -> HistoriaClinica:
        """
        Procesa el texto de una historia clínica y devuelve la entidad actualizada
        con los campos clínicos detectados por NLP.
        """
        pass
