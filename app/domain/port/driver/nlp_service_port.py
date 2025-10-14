from abc import ABC, abstractmethod
from app.domain.entity.historia_clinica import HistoriaClinica

class NLPServicePort(ABC):
    """
    Puerto que define la interfaz del servicio NLP.
    Este servicio toma una historia clínica y su texto asociado,
    ejecuta el pipeline de procesamiento (segmentación, POS, negaciones, extracción)
    y devuelve una instancia actualizada con los datos clínicos detectados.
    """

    @abstractmethod
    def procesar_historia(self, historia: HistoriaClinica, texto: str) -> HistoriaClinica:
        """
        Procesa el texto libre de una historia clínica y devuelve la entidad enriquecida
        con los resultados clínicos detectados (sin persistirlos aún).

        Parámetros:
        ----------
        historia : HistoriaClinica
            Entidad base que representa la historia clínica a analizar.
        texto : str
            Texto libre extraído del PDF o ingresado por el usuario.

        Retorna:
        -------
        HistoriaClinica
            Instancia de la entidad con los campos clínicos completados por NLP.
        """
        pass
