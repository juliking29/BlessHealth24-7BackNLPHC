from lxml import etree
import logging
from .sectioner import Sectioner
from .segmentation import Segmenter
from .tokenizer import RegexTokenizer
from .pos_tager import POSTagger
from .negex_es import NegExES
from .chunker import Chunker
from .umls_normalizer import UMLSNormalizer
from .extractor import Extractor

# Configuración del logger
logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

class PipelineService:
    """
    Orquesta todas las etapas del procesamiento NLP sobre una historia clínica.
    Cada etapa transforma el texto clínico en una estructura XML enriquecida,
    aplicando segmentación, etiquetado, detección de negaciones y extracción semántica.
    """

    def __init__(
        self,
        negex_rules_dir: str | None = None,
        spacy_model_path: str | None = None,
        catalogo_path: str | None = None
    ):
        # Directorios por defecto
        default_rules_dir = "app/application/service/pipeline/negex_rules"
        default_catalogo = f"{default_rules_dir}/secciones_catalogo.json"

        # Inicializar módulos del pipeline
        self.sectioner = Sectioner(catalogo_path=catalogo_path or default_catalogo)
        self.segmenter = Segmenter(
            medico_abbrev=["dx", "tto", "dosis", "hosp", "pac", "ud", "sint", "expl"]
        )
        self.tokenizer = RegexTokenizer()
        self.tagger = POSTagger(model_path=spacy_model_path)
        self.negex = NegExES(negex_rules_dir or default_rules_dir)
        self.chunker = Chunker()
        self.umls = UMLSNormalizer()
        self.extractor = Extractor()

        logger.info("✅ Pipeline NLP inicializado correctamente.")

    # -------------------------------------------------------------
    # ETAPA PRINCIPAL DEL PIPELINE
    # -------------------------------------------------------------
    def run(self, texto: str) -> dict:
        """
        Ejecuta el pipeline completo paso a paso sobre el texto de una historia clínica.
        Retorna un diccionario listo para almacenarse en la base de datos o para visualización.
        """
        try:
            if not texto or not texto.strip():
                logger.warning("⚠️ Texto vacío recibido. Se omite procesamiento NLP.")
                return {}

            # 1️⃣ SECCIONADOR: Detecta encabezados clínicos
            struct: etree._Element = self.sectioner.build_struct(texto)
            secciones = [s.get("sec_name") for s in struct.findall(".//section")]
            logger.info(f"📄 Secciones detectadas: {', '.join(secciones)}")

            # 2️⃣ SEGMENTACIÓN: Divide texto en oraciones
            struct = self.segmenter.apply(struct)
            logger.debug("✂️ Segmentación completada")

            # 3️⃣ TOKENIZACIÓN: Divide oraciones en tokens
            struct = self.tokenizer.apply(struct)
            logger.debug("🔤 Tokenización completada")

            # 4️⃣ POS TAGGING: Etiqueta gramaticalmente los tokens
            struct = self.tagger.apply(struct)
            logger.debug("🏷️ Etiquetado POS completado")

            # 5️⃣ NEGEX: Detección de negaciones
            struct = self.negex.apply(struct)
            logger.debug("🚫 Detección de negaciones aplicada")

            # 6️⃣ CHUNKER: Agrupa frases nominales clínicas
            struct = self.chunker.apply(struct)
            logger.debug("🧩 Chunking completado")

            # 7️⃣ UMLS NORMALIZER: Normalización semántica (opcional)
            struct = self.umls.apply(struct)
            logger.debug("🧠 Normalización UMLS completada")

            # 8️⃣ EXTRACTOR: Obtiene los datos finales limpios
            extracted_data = self.extractor.run(struct)

            # 🔹 Eliminamos la normalización forzada (“No se reporta…”)
            # Dejamos None si realmente no hay contenido.
            for k, v in extracted_data.items():
                if v is not None:
                    v = v.strip()
                    extracted_data[k] = v if v else None

            logger.info("📊 Extracción final completada exitosamente")

            return extracted_data

        except Exception as e:
            logger.exception(f"❌ Error en el procesamiento NLP: {e}")
            return {"error": str(e)}
