from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field


# ---------------------------
# Base schema para historia clínica
# ---------------------------
class HistoriaClinicaBase(BaseModel):
    id_paciente: int = Field(..., description="ID del paciente asociado a la historia clínica")

    # Datos generales clínicos
    tipo_sangre: Optional[str] = Field(None, max_length=3)
    alergias: Optional[str] = Field(None, max_length=255)
    enfermedades_cronicas: Optional[str] = Field(None, max_length=255)
    medicamentos_actuales: Optional[str] = Field(None)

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


class HistoriaClinicaCreate(HistoriaClinicaBase):
    pass


class HistoriaClinicaUpdate(HistoriaClinicaBase):
    id_historia: int = Field(..., description="Identificador único de la historia clínica")


class HistoriaClinicaResponse(HistoriaClinicaBase):
    id_historia: int
    fecha_creacion: Optional[datetime]
    fecha_ultima_actualizacion: Optional[datetime]

    class Config:
        orm_mode = True
