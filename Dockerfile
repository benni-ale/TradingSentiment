FROM python:3.11-slim

WORKDIR /app

# Installa dipendenze di sistema necessarie per lxml e altre librerie
RUN apt-get update && apt-get install -y \
    gcc \
    libxml2-dev \
    libxslt1-dev \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# Copia requirements e installa dipendenze Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia il codice dell'applicazione
COPY app.py .
COPY templates/ ./templates/
COPY static/ ./static/

# Esponi la porta
EXPOSE 8000

# Comando per avviare l'app
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]

