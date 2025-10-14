from app.domain.port.driven.repository_port import RepositoryPort
from app.domain.entity.historia_clinica import HistoriaClinica
from app.infrastructure.db.connector import get_connection
import logging

logger = logging.getLogger(__name__)


class HistoriaRepository(RepositoryPort):
    """
    Implementa el acceso a la base de datos Aiven MySQL para:
    - Leer historias clínicas originales.
    - Guardar resultados procesados del NLP en HISTORIAS_CLINICAS_NLP.
    - Actualizar la tabla principal HISTORIAS_CLINICAS con campos nuevos sin sobrescribir los existentes.
    """

    # -------------------------------------------------------------------
    # 🔹 Método: obtener_historia()
    # -------------------------------------------------------------------
    def obtener_historia(self, id_historia: int) -> HistoriaClinica:
        """
        Obtiene una historia clínica desde la tabla HISTORIAS_CLINICAS.
        """
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        query = "SELECT * FROM HISTORIAS_CLINICAS WHERE idHistoriaClinica=%s"
        cursor.execute(query, (id_historia,))
        row = cursor.fetchone()

        cursor.close()
        conn.close()

        if not row:
            raise ValueError(f"No se encontró la historia clínica con ID {id_historia}")

        logger.info(f"📄 Historia clínica ID={id_historia} obtenida correctamente.")

        return HistoriaClinica(
            id_historia=row["idHistoriaClinica"],
            id_paciente=row["idPaciente"],
            tipo_sangre=row.get("tipoSangre"),
            alergias=row.get("alergias"),
            enfermedades_cronicas=row.get("enfermedadesCronicas"),
            medicamentos_actuales=row.get("medicamentos"),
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
            observaciones=row.get("observaciones"),
            fecha_creacion=row.get("fechaCreacion"),
            fecha_ultima_actualizacion=row.get("fechaUltimaActualizacion")
        )

    # -------------------------------------------------------------------
    # 🔹 Método: guardar_resultado_nlp()
    # -------------------------------------------------------------------
    def guardar_resultado_nlp(self, historia: HistoriaClinica):
        """
        Inserta los resultados procesados por el NLP en la tabla HISTORIAS_CLINICAS_NLP.
        Solo guarda los campos que contienen datos válidos (no nulos ni vacíos).
        """

        conn = get_connection()
        cursor = conn.cursor()

        # Crear diccionario con los campos válidos
        campos = {
            "idHistoriaClinica": historia.id_historia,
            "idPaciente": historia.id_paciente,
            "tipoSangre": historia.tipo_sangre,
            "alergias": historia.alergias,
            "enfermedadesCronicas": historia.enfermedades_cronicas,
            "medicamentos": historia.medicamentos_actuales,
            "actividadFisica": historia.actividad_fisica,
            "alimentacionDiaria": historia.alimentacion_diaria,
            "suenio": historia.suenio,
            "sexualidad": historia.sexualidad,
            "viajes": historia.viajes,
            "alcohol": historia.alcohol,
            "sustanciasPsicoactivas": historia.sustancias_psicoactivas,
            "antecedentesPersonales": historia.antecedentes_personales,
            "antecedentesFamiliares": historia.antecedentes_familiares,
            "diagnosticosPrincipales": historia.diagnosticos_principales,
            "diagnosticosDiferenciales": historia.diagnosticos_diferenciales,
            "planManejo": historia.plan_manejo,
            "conductaTratamiento": historia.conducta_tratamiento,
            "remisiones": historia.remisiones,
            "examenesSolicitados": historia.examenes_solicitados,
            "educacionPaciente": historia.educacion_paciente,
            "epicrisis": historia.epicrisis,
            "observaciones": historia.observaciones,
            "modeloNLP": "v1.0.0"
        }

        campos_validos = {k: v for k, v in campos.items() if v is not None and str(v).strip() != ""}

        if len(campos_validos) <= 3:
            logger.warning(f"⚠️ No se detectaron datos válidos para guardar en NLP (ID={historia.id_historia}).")
            cursor.close()
            conn.close()
            return

        columnas = ", ".join(campos_validos.keys())
        placeholders = ", ".join(["%s"] * len(campos_validos))
        valores = list(campos_validos.values())

        query = f"INSERT INTO HISTORIAS_CLINICAS_NLP ({columnas}) VALUES ({placeholders})"

        try:
            cursor.execute(query, valores)
            conn.commit()
            logger.info(f"✅ Resultados NLP guardados para historia ID={historia.id_historia}.")
        except Exception as e:
            logger.error(f"❌ Error al guardar resultados NLP: {e}")
            conn.rollback()
        finally:
            cursor.close()
            conn.close()

    # -------------------------------------------------------------------
    # 🔹 Método: actualizar_historia()
    # -------------------------------------------------------------------
    def actualizar_historia(self, historia: HistoriaClinica):
        """
        Actualiza solo los campos con información nueva o procesada
        dentro de la tabla principal HISTORIAS_CLINICAS, sin sobrescribir datos previos válidos.
        """
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        # Cargar los datos actuales desde la BD
        cursor.execute("SELECT * FROM HISTORIAS_CLINICAS WHERE idHistoriaClinica=%s", (historia.id_historia,))
        actual = cursor.fetchone()

        if not actual:
            logger.warning(f"⚠️ No se encontró historia ID={historia.id_historia} para actualización.")
            cursor.close()
            conn.close()
            return

        # Construir campos actualizables
        campos_actualizables = {
            "tipoSangre": historia.tipo_sangre,
            "alergias": historia.alergias,
            "enfermedadesCronicas": historia.enfermedades_cronicas,
            "medicamentos": historia.medicamentos_actuales,
            "actividadFisica": historia.actividad_fisica,
            "alimentacionDiaria": historia.alimentacion_diaria,
            "suenio": historia.suenio,
            "sexualidad": historia.sexualidad,
            "viajes": historia.viajes,
            "alcohol": historia.alcohol,
            "sustanciasPsicoactivas": historia.sustancias_psicoactivas,
            "antecedentesPersonales": historia.antecedentes_personales,
            "antecedentesFamiliares": historia.antecedentes_familiares,
            "diagnosticosPrincipales": historia.diagnosticos_principales,
            "diagnosticosDiferenciales": historia.diagnosticos_diferenciales,
            "planManejo": historia.plan_manejo,
            "conductaTratamiento": historia.conducta_tratamiento,
            "remisiones": historia.remisiones,
            "examenesSolicitados": historia.examenes_solicitados,
            "educacionPaciente": historia.educacion_paciente,
            "epicrisis": historia.epicrisis,
            "observaciones": historia.observaciones
        }

        updates = []
        valores = []

        for campo, valor in campos_actualizables.items():
            if valor and (not actual.get(campo) or actual.get(campo).strip() == ""):
                updates.append(f"{campo} = %s")
                valores.append(valor)

        if not updates:
            logger.info(f"ℹ️ No hay cambios nuevos para actualizar en historia ID={historia.id_historia}.")
            cursor.close()
            conn.close()
            return

        valores.append(historia.id_historia)
        query = f"UPDATE HISTORIAS_CLINICAS SET {', '.join(updates)}, fechaUltimaActualizacion = NOW() WHERE idHistoriaClinica = %s"

        try:
            cursor.execute(query, valores)
            conn.commit()
            logger.info(f"✅ Historia clínica ID={historia.id_historia} actualizada correctamente.")
        except Exception as e:
            logger.error(f"❌ Error al actualizar historia clínica: {e}")
            conn.rollback()
        finally:
            cursor.close()
            conn.close()
