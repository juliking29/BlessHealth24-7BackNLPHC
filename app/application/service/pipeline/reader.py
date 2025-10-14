import re
from pathlib import Path
from pdfminer.high_level import extract_text

class DocumentReader:
    """
    Lee un PDF y devuelve texto bruto limpio y parcialmente anonimizado.
    """
    def pdf_to_text(self, pdf_path: str | Path) -> str:
        pdf_path = str(pdf_path)
        texto = extract_text(pdf_path) or ""

        # Limpieza básica
        texto = texto.replace("\r", "\n")
        texto = re.sub(r"\n{2,}", "\n", texto)
        texto = re.sub(r"\s+", " ", texto).strip()

        # Corrección de encabezados en mayúsculas
        texto = re.sub(r"\b([A-ZÁÉÍÓÚÑ]{3,})\b", lambda m: m.group(1).capitalize(), texto)

        # Anonimización mínima (solo ejemplo)
        texto = re.sub(r"\b\d{6,}\b", "[ID]", texto)
        texto = re.sub(r"\b[\w\.-]+@[\w\.-]+\b", "[EMAIL]", texto)

        return texto
