FROM python:3.11-slim

# Definir directorio de trabajo
WORKDIR /app

# Copiar dependencias primero para aprovechar la cache
COPY requirements.txt .

# Instalar dependencias del sistema (OCR y libs necesarias para PDF/imágenes)
RUN apt-get update && apt-get install -y --no-install-recommends \
    tesseract-ocr \
    libtesseract-dev \
    libgl1 \
    poppler-utils \
    && rm -rf /var/lib/apt/lists/*

# Instalar dependencias de Python
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el código de la app
COPY . .

# Exponer el puerto
EXPOSE 3001

# Comando de ejecución
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "3001"]
