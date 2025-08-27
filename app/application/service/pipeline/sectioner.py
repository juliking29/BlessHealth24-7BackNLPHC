import json
from lxml import etree
from typing import List, Dict

class Sectioner:
    """
    Construye un XML intermedio: <struct><raw>...</raw><section sec_name="...">...</section>...</struct>
    Heurística: parte el texto por líneas; detecta encabezados y agrupa hasta el siguiente.
    """
    
    def __init__(self, catalogo_path: str):
        self.secciones_catalogo = self.cargar_catalogo(catalogo_path)

    def cargar_catalogo(self, path: str) -> Dict[str, List[str]]:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def build_struct(self, texto: str) -> etree._Element:
        root = etree.Element("struct")
        raw = etree.SubElement(root, "raw")
        raw.text = texto

        lineas = [l.strip() for l in texto.splitlines()]
        sec_actual = None

        def normaliza(s: str) -> str:
            return " ".join(s.lower().split())

        for ln in lineas:
            lnn = normaliza(ln)
            # ¿Es encabezado?
            candidato = None
            for canon, variantes in self.secciones_catalogo.items():
                if any(lnn.startswith(v) for v in variantes):
                    candidato = canon
                    break
            if candidato:
                sec_actual = etree.SubElement(root, "section", sec_name=candidato, sec_type="Texto")
                continue

            if sec_actual is None:
                # si no detectó sección todavía, crea “General”
                sec_actual = etree.SubElement(root, "section", sec_name="General", sec_type="Texto")

            # Añade contenido como texto concatenado; el segmentador luego lo divide
            sec_actual.text = ((sec_actual.text or "") + "\n" + ln).strip()

        return root
