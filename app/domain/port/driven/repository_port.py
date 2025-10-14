from abc import ABC, abstractmethod
from app.domain.entity.historia_clinica import HistoriaClinica

class RepositoryPort(ABC):
    """
    Puerto que define la interfaz para interactuar con la base de datos.
    Define las operaciones permitidas tanto sobre las historias originales
    como sobre los resultados NLP derivados.
    """

    # -------------------------------------------------------------------
    # 🔹 Lectura: historia clínica base
    # -------------------------------------------------------------------
    @abstractmethod
    def obtener_historia(self, id_historia: int) -> HistoriaClinica:
        """
        Recupera una historia clínica original desde la base de datos principal (HISTORIAS_CLINICAS).
        """
        pass

    # -------------------------------------------------------------------
    # 🔹 Escritura: resultados del procesamiento NLP
    # -------------------------------------------------------------------
    @abstractmethod
    def guardar_resultado_nlp(self, historia: HistoriaClinica):
        """
        Guarda los resultados procesados por el motor NLP en la tabla HISTORIAS_CLINICAS_NLP.
        No modifica los registros originales de HISTORIAS_CLINICAS.
        """
        pass
