from abc import ABC, abstractmethod
from app.domain.entity.historia_clinica import HistoriaClinica

class RepositoryPort(ABC):
    """
    Puerto que define la interfaz para interactuar con la base de datos.
    La implementación concreta estará en infraestructura/repository/historia_repository.py
    """
    
    @abstractmethod
    def guardar_historia(self, historia: HistoriaClinica):
        """
        Guarda o actualiza la historia clínica procesada en la DB.
        """
        pass

    @abstractmethod
    def obtener_historia(self, id_historia: int) -> HistoriaClinica:
        """
        Recupera una historia clínica desde la DB para completar datos si es necesario.
        """
        pass
