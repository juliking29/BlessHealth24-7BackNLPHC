import pytest
from datetime import datetime
from app.domain.entity.historia_clinica import HistoriaClinica

def test_crear_historia_clinica():
    """Validar creación de entidad HistoriaClinica"""
    historia = HistoriaClinica(
        id_historia=1,
        id_paciente=10,
        tipo_sangre="A+",
        alergias="Ninguna",
        enfermedades_cronicas="Diabetes",
        medicamentos_actuales="Metformina",
        antecedentes_familiares="Padre hipertenso",
        observaciones_generales="Paciente estable",
        fecha_creacion=datetime.now(),
        fecha_ultima_actualizacion=None
    )

    assert historia.id_paciente == 10
    assert historia.tipo_sangre == "A+"
    assert historia.medicamentos_actuales == "Metformina"

def test_actualizar_observaciones():
    """Verificar que se puedan actualizar las observaciones"""
    historia = HistoriaClinica(
        id_historia=2,
        id_paciente=20,
        tipo_sangre="O-",
        observaciones_generales="Sin novedades"
    )
    historia.observaciones_generales = "Paciente con dolor de cabeza"
    assert historia.observaciones_generales == "Paciente con dolor de cabeza"
