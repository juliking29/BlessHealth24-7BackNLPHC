from dataclasses import dataclass

@dataclass
class EntidadMedica:
    """
    Representa información extraída automáticamente del texto
    de la historia clínica (pipeline NLP).
    """
    tipo: str   # Ej: "Sintoma", "Medicamento", "Alergia", "Diagnostico"
    valor: str  # Texto detectado
