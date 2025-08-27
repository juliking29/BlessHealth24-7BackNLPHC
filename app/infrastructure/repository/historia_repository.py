from app.domain.port.driven.repository_port import RepositoryPort
from app.domain.entity.historia_clinica import HistoriaClinica
from app.infrastructure.db.connector import get_connection

class HistoriaRepository(RepositoryPort):
    """
    Implementa el acceso real a la DB MySQL Aiven para historia clínica.
    """

    def guardar_historia(self, historia: HistoriaClinica):
        conn = get_connection()
        cursor = conn.cursor()

        query = """
        UPDATE HISTORIAS_CLINICAS 
        SET tipoSangre=%s, alergias=%s, enfermedadesCronicas=%s,
            medicamentosActuales=%s, actividadFisica=%s, alimentacionDiaria=%s,
            suenio=%s, sexualidad=%s, viajes=%s, alcohol=%s, sustanciasPsicoactivas=%s,
            antecedentesPersonales=%s, antecedentesFamiliares=%s,
            diagnosticosPrincipales=%s, diagnosticosDiferenciales=%s,
            planManejo=%s, conductaTratamiento=%s, remisiones=%s, examenesSolicitados=%s,
            educacionPaciente=%s, epicrisis=%s, observacionesGenerales=%s,
            fechaUltimaActualizacion=NOW()
        WHERE idHistoriaClinica=%s
        """
        cursor.execute(query, (
            historia.tipo_sangre,
            historia.alergias,
            historia.enfermedades_cronicas,
            historia.medicamentos_actuales,
            historia.actividad_fisica,
            historia.alimentacion_diaria,
            historia.suenio,
            historia.sexualidad,
            historia.viajes,
            historia.alcohol,
            historia.sustancias_psicoactivas,
            historia.antecedentes_personales,
            historia.antecedentes_familiares,
            historia.diagnosticos_principales,
            historia.diagnosticos_diferenciales,
            historia.plan_manejo,
            historia.conducta_tratamiento,
            historia.remisiones,
            historia.examenes_solicitados,
            historia.educacion_paciente,
            historia.epicrisis,
            historia.observaciones_generales,
            historia.id_historia
        ))
        conn.commit()
        cursor.close()
        conn.close()

    def obtener_historia(self, id_historia: int) -> HistoriaClinica:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        query = "SELECT * FROM HISTORIAS_CLINICAS WHERE idHistoriaClinica=%s"
        cursor.execute(query, (id_historia,))
        row = cursor.fetchone()

        cursor.close()
        conn.close()

        if row:
            return HistoriaClinica(
                id_historia=row["idHistoriaClinica"],
                id_paciente=row["idPaciente"],
                tipo_sangre=row.get("tipoSangre"),
                alergias=row.get("alergias"),
                enfermedades_cronicas=row.get("enfermedadesCronicas"),
                medicamentos_actuales=row.get("medicamentosActuales"),
                actividad_fisica=row.get("actividadFisica"),
                alimentacion_diaria=row.get("alimentacionDiaria"),
                suenio=row.get("suenio"),
                sexualidad=row.get("sexualidad"),
                viajes=row.get("viajes"),
                alcohol=row.get("alcohol"),
                sustancias_psicoactivas=row.get("sustanciasPsicoactivas"),
                antecedentes_personales=row.get("antecedentesPersonales"),
                antecedentes_familiares=row.get("antecedentesFamiliares"),
                diagnosticos_principales=row.get("diagnosticosPrincipales"),
                diagnosticos_diferenciales=row.get("diagnosticosDiferenciales"),
                plan_manejo=row.get("planManejo"),
                conducta_tratamiento=row.get("conductaTratamiento"),
                remisiones=row.get("remisiones"),
                examenes_solicitados=row.get("examenesSolicitados"),
                educacion_paciente=row.get("educacionPaciente"),
                epicrisis=row.get("epicrisis"),
                observaciones_generales=row.get("observacionesGenerales"),
                fecha_creacion=row.get("fechaCreacion"),
                fecha_ultima_actualizacion=row.get("fechaUltimaActualizacion")
            )
        else:
            raise ValueError(f"No se encontró historia clínica {id_historia}")
