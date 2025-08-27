from lxml import etree
from .sectioner import Sectioner
from .segmentation import Segmenter
from .tokenizer import RegexTokenizer
from .pos_tager import POSTagger
from .negex_es import NegExES
from .chunker import Chunker
from .umls_normalizer import UMLSNormalizer
from .extractor import Extractor

class PipelineService:
    def __init__(self, negex_rules_dir: str | None = None, spacy_model_path: str | None = None, catalogo_path: str | None = None):
        # Asegúrate de pasar la ruta del catálogo al instanciar Sectioner
        self.sectioner = Sectioner(catalogo_path=catalogo_path) if catalogo_path else Sectioner(catalogo_path='app/application/service/pipeline/negex_rules/secciones_catalogo.json')
        
        # CORREGIDO: Usar Segmenter (la clase) en lugar de segmentation (el módulo)
        self.segmenter = Segmenter(medico_abbrev=["dx", "tto", "dosis", "hosp", "pac", "ud", "sint", "expl"])
        self.tokenizer = RegexTokenizer()
        self.tagger = POSTagger(model_path=spacy_model_path)
        self.negex = NegExES(negex_rules_dir) if negex_rules_dir else NegExES(rules_dir="app/application/service/pipeline/negex_rules")
        self.chunker = Chunker()
        self.umls = UMLSNormalizer()
        self.extractor = Extractor()

    def run(self, texto: str) -> dict:
        # 1. Sectioner: Construye la estructura XML inicial
        struct: etree._Element = self.sectioner.build_struct(texto)

        # 2. Segmenter: Divide el texto en líneas/sentencias
        struct = self.segmenter.apply(struct)

        # 3. Tokenizer: Divide las sentencias en tokens
        struct = self.tokenizer.apply(struct)

        # 4. POS Tagger: Asigna etiquetas de parte del habla a los tokens
        struct = self.tagger.apply(struct)

        # 5. NegEx: Detecta negaciones
        struct = self.negex.apply(struct)

        # 6. Chunker: Identifica frases nominales/verbales (entidades)
        struct = self.chunker.apply(struct)

        # 7. UMLS Normalizer: Normaliza la terminología médica (si aplica y está configurado)
        struct = self.umls.apply(struct)

        # 8. Extractor: Extrae la información final en un diccionario
        extracted_data = self.extractor.run(struct)
        
        return extracted_data


