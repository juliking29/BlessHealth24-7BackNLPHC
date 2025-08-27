from lxml import etree

class POSTagger:
    """
    Si tienes tu BigramTagger entrenado (SPACCC), cárgalo aquí.
    Fallback: spaCy es_core_news_sm.
    """
    def __init__(self, model_path: str | None = None):
        self.model = None
        self.use_spacy = True
        
        # Intentar cargar modelo personalizado si se proporciona la ruta
        if model_path:
            try:
                import pickle
                with open(model_path, "rb") as f:
                    self.model = pickle.load(f)
                    self.use_spacy = False
                    print(f"Modelo POS personalizado cargado desde: {model_path}")
            except Exception as e:
                print(f"Error cargando modelo personalizado: {e}. Usando spaCy como fallback.")
                self.model = None
                self.use_spacy = True
        
        # Configurar spaCy como fallback o opción principal
        if self.use_spacy:
            try:
                import spacy
                self.nlp = spacy.load("es_core_news_sm")
                print("Modelo spaCy es_core_news_sm cargado correctamente")
            except OSError:
                raise OSError(
                    "No se pudo cargar el modelo spaCy 'es_core_news_sm'. "
                    "Instálalo ejecutando: python -m spacy download es_core_news_sm"
                )

    def apply(self, struct_xml: etree._Element) -> etree._Element:
        for line in struct_xml.findall(".//line"):
            toks = [t.text for t in line.findall("./token") if t.text]
            if not toks:
                continue
            
            # Usar modelo personalizado si está disponible
            if self.model and not self.use_spacy:
                try:
                    tagged = self.model.tag(toks)
                    for t, (_, pos) in zip(line.findall("./token"), tagged):
                        if t.text:  # Solo procesar tokens con texto
                            t.set("pos", pos)
                except Exception as e:
                    print(f"Error con modelo personalizado: {e}. Usando spaCy como fallback.")
                    self._apply_spacy(line, toks)
            else:
                # Usar spaCy
                self._apply_spacy(line, toks)
                
        return struct_xml
    
    def _apply_spacy(self, line, toks):
        """Método auxiliar para aplicar etiquetado POS con spaCy"""
        doc = self.nlp(" ".join(toks))
        tokens_xml = [t for t in line.findall("./token") if t.text]
        
        # Asegurar que coincidan el número de tokens
        for t, sp in zip(tokens_xml, doc):
            t.set("pos", sp.pos_)
