from dataclasses import dataclass
from typing import Optional
from datetime import datetime

@dataclass
class HistoriaClinica:
    id_historia: int
    id_paciente: int

    # Datos generales clínicos
    tipo_sangre: Optional[str] = None
    alergias: Optional[str] = None
    enfermedades_cronicas: Optional[str] = None
    medicamentos_actuales: Optional[str] = None

    # Hábitos
    actividad_fisica: Optional[str] = None
    alimentacion_diaria: Optional[str] = None
    suenio: Optional[str] = None
    sexualidad: Optional[str] = None
    viajes: Optional[str] = None
    alcohol: Optional[str] = None
    sustancias_psicoactivas: Optional[str] = None

    # Antecedentes
    antecedentes_personales: Optional[str] = None
    antecedentes_familiares: Optional[str] = None

    # Diagnósticos
    diagnosticos_principales: Optional[str] = None
    diagnosticos_diferenciales: Optional[str] = None

    # Plan de manejo / conducta
    plan_manejo: Optional[str] = None
    conducta_tratamiento: Optional[str] = None
    remisiones: Optional[str] = None
    examenes_solicitados: Optional[str] = None
    educacion_paciente: Optional[str] = None
    epicrisis: Optional[str] = None

    # Otros
    observaciones_generales: Optional[str] = None

    # Auditoría
    fecha_creacion: Optional[datetime] = None
    fecha_ultima_actualizacion: Optional[datetime] = None

