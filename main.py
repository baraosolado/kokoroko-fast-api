import io
import os
import secrets
import numpy as np
import soundfile as sf
from fastapi import FastAPI, HTTPException, Security
from fastapi.security import APIKeyHeader
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from kokoro import KPipeline

app = FastAPI(title="Kokoro TTS API - PT-BR")

# ---------------------------------------------------------------------------
# Autenticação por API Key
# Configure a variável de ambiente TTS_API_KEY no Easypanel.
# Se não estiver definida, gera uma chave aleatória e imprime no log
# (útil para o primeiro start — copie do log e salve no Easypanel).
# ---------------------------------------------------------------------------
_env_key = os.getenv("TTS_API_KEY")
if not _env_key:
    _env_key = secrets.token_urlsafe(32)
    print(f"⚠️  TTS_API_KEY não definida! Usando chave temporária: {_env_key}")
    print("   Defina TTS_API_KEY nas variáveis de ambiente do Easypanel.")

API_KEY = _env_key
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

def require_api_key(key: str = Security(api_key_header)):
    if not key or not secrets.compare_digest(key, API_KEY):
        raise HTTPException(status_code=401, detail="API key inválida ou ausente.")
    return key

# ---------------------------------------------------------------------------
# Modelo TTS
# ---------------------------------------------------------------------------
pipeline = KPipeline(lang_code="p", repo_id="hexgrad/Kokoro-82M")

# Vozes disponíveis em PT-BR:
# pf_dora  -> feminino
# pm_alex  -> masculino
# pm_santa -> masculino (alternativo)
DEFAULT_VOICE = "pf_dora"

class TTSRequest(BaseModel):
    text: str
    voice: str = DEFAULT_VOICE
    speed: float = 1.0  # 0.5 a 2.0


# /health é público — usado pelo Easypanel para healthcheck
@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/tts", dependencies=[Security(require_api_key)])
def tts(req: TTSRequest):
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Texto não pode ser vazio.")

    if len(req.text) > 2000:
        raise HTTPException(status_code=400, detail="Texto muito longo (máx 2000 chars).")

    try:
        chunks = []
        for _, _, audio_chunk in pipeline(req.text, voice=req.voice, speed=req.speed):
            chunks.append(audio_chunk)

        audio = np.concatenate(chunks)

        buffer = io.BytesIO()
        sf.write(buffer, audio, 24000, format="WAV")
        buffer.seek(0)

        return StreamingResponse(
            buffer,
            media_type="audio/wav",
            headers={"Content-Disposition": "inline; filename=tts.wav"},
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/voices", dependencies=[Security(require_api_key)])
def list_voices():
    return {
        "voices": [
            {"id": "pf_dora", "gender": "feminino", "lang": "pt-BR"},
            {"id": "pm_alex", "gender": "masculino", "lang": "pt-BR"},
            {"id": "pm_santa", "gender": "masculino", "lang": "pt-BR"},
        ]
    }
