from lxml import etree
from typing import Dict, List
import re

SECCION_A_CAMPO = {
    "Alergias": "alergias",
    "EnfermedadesCronicas": "enfermedadesCronicas",
    "Medicacion": "medicamentos",
    "Antecedentes": "antecedentesPersonales",
    "AntecedentesFamiliares": "antecedentesFamiliares",
    "Diagnostico": "diagnosticosPrincipales",
    "DiagnosticoDiferencial": "diagnosticosDiferenciales",
    "Tratamiento": "conductaTratamiento",
    "PlanManejo": "planManejo",
    "Remisiones": "remisiones",
    "ExamenesSolicitados": "examenesSolicitados",
    "EducacionPaciente": "educacionPaciente",
    "Epicrisis": "epicrisis",
    "ActividadFisica": "actividadFisica",
    "AlimentacionDiaria": "alimentacionDiaria",
    "Suenio": "suenio",
    "Sexualidad": "sexualidad",
    "Viajes": "viajes",
    "Alcohol": "alcohol",
    "SustanciasPsicoactivas": "sustanciasPsicoactivas",
}

class Extractor:
    """
    Extrae información clínica desde el XML estructurado.
    🔹 Detecta negaciones reales.
    🔹 Limpia texto sin sobreescribir con “No se reporta…” cuando hay contenido real.
    """

    def _tokens_de_seccion(self, xml, sec_name) -> List[str]:
        toks, negados = [], []

        for t in xml.findall(f'.//section[@sec_name="{sec_name}"]//token'):
            texto = (t.text or "").strip()
            if not texto:
                continue
            if t.get("neg") == "1":
                negados.append(texto)
            else:
                toks.append(texto)

        # Si toda la sección está negada y no hay texto afirmativo
        if negados and not toks:
            frase = self._frase_negada(sec_name, negados)
            return [frase] if frase else []
        return toks

    def _frase_negada(self, sec_name: str, negados: List[str]) -> str:
        sec = sec_name.lower()
        if "alerg" in sec:
            return "Sin alergias conocidas"
        if "enfermedad" in sec:
            return "No se identifican enfermedades crónicas"
        if "medic" in sec:
            return "No consume medicación habitual"
        if "sustancia" in sec:
            return "Niega consumo de sustancias psicoactivas"
        if "alcohol" in sec:
            return "Consumo ocasional o nulo"
        if "viaje" in sec:
            return "No ha realizado viajes recientes"
        if "antecedente" in sec:
            return "Sin antecedentes relevantes"
        return f"Sin hallazgos relevantes en {sec_name.lower()}"

    def _limpiar_texto(self, texto: str | None) -> str | None:
        if not texto:
            return None
        texto = re.sub(r"\s+", " ", texto).strip()
        texto = re.sub(r"\b(\w+)( \1\b)+", r"\1", texto, flags=re.IGNORECASE)
        if len(texto) < 3:
            return None
        return texto[0].upper() + texto[1:]

    def run(self, struct_xml: etree._Element) -> Dict[str, str | None]:
        out: Dict[str, str | None] = {}

        for sec, campo in SECCION_A_CAMPO.items():
            toks = self._tokens_de_seccion(struct_xml, sec)
            texto = self._limpiar_texto(" ".join(toks)) if toks else None
            out[campo] = texto  # ahora no se rellena con "No se reporta…"

        general_toks = self._tokens_de_seccion(struct_xml, "General")
        out["observaciones"] = (
            self._limpiar_texto(" ".join(general_toks)) if general_toks else None
        )

        return out
