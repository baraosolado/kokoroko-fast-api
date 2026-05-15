import io
import numpy as np
import soundfile as sf
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from kokoro import KPipeline

app = FastAPI(title="Kokoro TTS API - PT-BR")

# Carrega o pipeline uma vez na inicialização (evita reload a cada request)
# lang_code="p" = Brazilian Portuguese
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


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/tts")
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

        # Converte para WAV em memória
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


@app.get("/voices")
def list_voices():
    return {
        "voices": [
            {"id": "pf_dora", "gender": "feminino", "lang": "pt-BR"},
            {"id": "pm_alex", "gender": "masculino", "lang": "pt-BR"},
            {"id": "pm_santa", "gender": "masculino", "lang": "pt-BR"},
        ]
    }
