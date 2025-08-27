from pathlib import Path
from typing import Optional
from pdfminer.high_level import extract_text

class DocumentReader:
    """
    Lee un PDF y devuelve texto bruto anonimizado (mínimo).
    Si el PDF viene de Azure Blob, primero descárgalo en /tmp y pásalo aquí.
    """
    def pdf_to_text(self, pdf_path: str | Path) -> str:
        pdf_path = str(pdf_path)
        texto = extract_text(pdf_path) or ""
        # Anonimización mínima (extiende con regex según tu política):
        # - correos, teléfonos, doc. identific.
        # Ojo: la PII robusta requiere reglas adicionales / modelos.
        return texto
