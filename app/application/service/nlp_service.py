from app.domain.port.driver.nlp_service_port import NLPServicePort
from app.domain.entity.historia_clinica import HistoriaClinica
from .pipeline.pipeline_service import PipelineService
import os

class NLPService(NLPServicePort):
    def __init__(self):
        # Asegúrate de que la ruta a las reglas de NegEx sea correcta
        negex_rules_path = os.path.join(os.path.dirname(__file__), "pipeline", "negex_rules")
        
        # Ruta al archivo JSON que contiene el catálogo
        catalogo_path = os.path.join(os.path.dirname(__file__), "pipeline", "negex_rules", "secciones_catalogo.json")
        
        # Puedes pasar el path del modelo spaCy si lo tienes entrenado, o dejarlo en None para que use el default
        self.pipeline = PipelineService(negex_rules_dir=negex_rules_path, spacy_model_path=None, catalogo_path=catalogo_path)

    def procesar_historia(self, historia: HistoriaClinica, texto: str) -> HistoriaClinica:
        datos = self.pipeline.run(texto)
        # Mapear respetando NOMBRES DE LA ENTIDAD
        historia.alergias = datos.get("alergias")
        historia.medicamentos_actuales = datos.get("medicamentos_actuales")
        historia.antecedentes_personales = datos.get("antecedentes_personales")
        historia.antecedentes_familiares = datos.get("antecedentes_familiares")
        historia.diagnosticos_principales = datos.get("diagnosticos_principales")
        historia.conducta_tratamiento = datos.get("conducta_tratamiento")
        historia.examenes_solicitados = datos.get("examenes_solicitados")
        historia.educacion_paciente = datos.get("educacion_paciente")
        historia.epicrisis = datos.get("epicrisis")
        historia.observaciones_generales = datos.get("observaciones_generales")
        return historia
