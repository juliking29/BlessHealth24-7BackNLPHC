# test_pdf.py
import sys
sys.path.append('.')

from app.infrastructure.pdf.pdf_reader import extract_text

file_path = r"C:\DEV\flutter\Historia_Clinica_Juliana_Chavez_King_Extendida-1.pdf"

try:
    texto = extract_text(file_path)
    print("✅ Texto extraído:")
    print(texto[:500] + "..." if len(texto) > 500 else texto)
    print(f"Longitud del texto: {len(texto)} caracteres")
except Exception as e:
    print(f"❌ Error: {e}")