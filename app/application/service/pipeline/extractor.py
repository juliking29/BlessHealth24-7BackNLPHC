from lxml import etree
from typing import Dict, List

SECCION_A_CAMPO = {
    "Alergias": "alergias",
    "Medicacion": "medicamentos_actuales",
    "Antecedentes": "antecedentes_personales",
    "AntecedentesFamiliares": "antecedentes_familiares",
    "Diagnostico": "diagnosticos_principales",
    "Tratamiento": "conducta_tratamiento",
    "ExamenesSolicitados": "examenes_solicitados",
    "EducacionPaciente": "educacion_paciente",
    "Epicrisis": "epicrisis",
}

class Extractor:
    """
    Reglas simples por sección: concatena tokens NO negados y con POS nominal/verbal.
    Puedes reemplazar por XPath y filtros por CUI/semantic-types si UMLS está activo.
    """
    def _tokens_de_seccion(self, xml, sec_name) -> List[str]:
        toks = []
        for t in xml.findall(f'.//section[@sec_name="{sec_name}"]//token'):
            if t.get("neg") == "1":
                continue
            pos = t.get("pos", "")
            if pos.startswith(("N", "V", "A")):  # nombres/verbos/adjetivos
                if t.text and t.text.isalnum():
                    toks.append(t.text)
        return toks

    def run(self, struct_xml: etree._Element) -> Dict[str, str | None]:
        out: Dict[str, str | None] = {}
        for sec, campo in SECCION_A_CAMPO.items():
            toks = self._tokens_de_seccion(struct_xml, sec)
            out[campo] = " ".join(toks) if toks else None

        # Observaciones generales (si existe sección General)
        general_toks = self._tokens_de_seccion(struct_xml, "General")
        out["observaciones_generales"] = " ".join(general_toks) if general_toks else None

        return out
