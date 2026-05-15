FROM python:3.11-slim

WORKDIR /app

# Dependências de sistema (soundfile precisa de libsndfile)
RUN apt-get update && apt-get install -y \
    libsndfile1 \
    espeak-ng \
    && rm -rf /var/lib/apt/lists/*

# Instala dependências Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Pré-baixa o modelo durante o build (evita cold start no primeiro request)
RUN python -c "\
from kokoro import KPipeline; \
KPipeline(lang_code='p', repo_id='hexgrad/Kokoro-82M')" \
    || echo "Model will be downloaded on first start"

COPY main.py .

EXPOSE 8000

# 2 workers para aproveitar os 2 vCPUs da VPS
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
