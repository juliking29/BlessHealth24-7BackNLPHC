from lxml import etree
from app.infrastructure.db.connector import get_connection

SQL_CANDIDATOS = """
SELECT conso.CUI, conso.STR
FROM MRCONSO conso
JOIN (
   SELECT LUI FROM MRXW_SPA WHERE WD LIKE %s LIMIT 150
) spa ON conso.LUI = spa.LUI
WHERE conso.LAT='SPA' AND conso.SUPPRESS='N'
LIMIT 150;
"""

class UMLSNormalizer:
    """
    Normalización jerárquica tipo TFG. Si UMLS no está cargado, simplemente salta.
    """
    def _candidatos(self, surface: str):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute(SQL_CANDIDATOS, (f"%{surface}%",))
            rows = cur.fetchall()
            cur.close(); conn.close()
            return rows
        except Exception:
            return []

    def apply(self, struct_xml: etree._Element) -> etree._Element:
        for chunk in struct_xml.findall(".//chunk"):
            toks = [t.text for t in chunk.findall("./token")]
            if not toks:
                continue
            # ventanas decrecientes
            for w in (len(toks), max(1, len(toks)-1), 1):
                found = False
                for i in range(0, len(toks)-w+1):
                    q = " ".join(toks[i:i+w])
                    cands = self._candidatos(q)
                    if cands:
                        cui, term = cands[0]
                        for t in chunk.findall("./token"):
                            info = etree.SubElement(t, "info"); info.set("CUI", cui); info.set("STR", term)
                        found = True
                        break
                if found: break
        return struct_xml
