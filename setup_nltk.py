#!/usr/bin/env python3
"""
Script para descargar y configurar dependencias NLTK necesarias para el pipeline NLP.
Ejecutar una sola vez antes de usar el sistema.
"""

import nltk
import sys
import os

def download_nltk_data():
    """Descarga los datos necesarios de NLTK"""
    print("Descargando datos NLTK necesarios...")
    
    # Lista de recursos NLTK requeridos
    required_resources = [
        'punkt',           # Para tokenización de sentencias
        'stopwords',       # Palabras vacías (útil para análisis)
        'averaged_perceptron_tagger',  # POS tagger alternativo
    ]
    
    failed_downloads = []
    
    for resource in required_resources:
        try:
            print(f"Descargando {resource}...")
            nltk.download(resource, quiet=True)
            print(f"✓ {resource} descargado correctamente")
        except Exception as e:
            print(f"✗ Error descargando {resource}: {e}")
            failed_downloads.append(resource)
    
    if failed_downloads:
        print(f"\nAdvertencia: No se pudieron descargar: {failed_downloads}")
        return False
    else:
        print("\nTodos los recursos NLTK descargados exitosamente")
        return True

def verify_nltk_data():
    """Verifica que los datos NLTK estén disponibles"""
    print("\nVerificando disponibilidad de datos NLTK...")
    
    try:
        # Verificar punkt tokenizer
        from nltk.tokenize import sent_tokenize
        test_text = "Esta es una prueba. ¿Funciona correctamente?"
        sentences = sent_tokenize(test_text, language='spanish')
        print(f"✓ Tokenizador de sentencias funciona: {len(sentences)} sentencias detectadas")
        
        return True
    except Exception as e:
        print(f"✗ Error verificando datos NLTK: {e}")
        return False

if __name__ == "__main__":
    print("=== Configuración NLTK para Pipeline NLP ===\n")
    
    # Crear directorio NLTK data si no existe
    nltk_data_dir = os.path.expanduser('~/nltk_data')
    if not os.path.exists(nltk_data_dir):
        os.makedirs(nltk_data_dir)
        print(f"Directorio NLTK creado: {nltk_data_dir}")
    
    # Descargar recursos
    success = download_nltk_data()
    
    if success:
        # Verificar instalación
        if verify_nltk_data():
            print("\n🎉 Configuración NLTK completada exitosamente")
            sys.exit(0)
        else:
            print("\n❌ Error en la verificación")
            sys.exit(1)
    else:
        print("\n❌ Error en la descarga de recursos")
        sys.exit(1)