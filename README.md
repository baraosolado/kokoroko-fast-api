# Kokoro TTS API — PT-BR
> FastAPI + Kokoro-82M rodando em CPU-only (Hostinger VPS 2vCPU / 8GB RAM)

## Deploy no Easypanel

### Opção 1 — GitHub (recomendada)
1. Suba esta pasta para um repositório GitHub (pode ser privado)
2. No Easypanel → **Create Service → App**
3. Conecte o repo e selecione a branch `main`
4. Easypanel vai detectar o `Dockerfile` automaticamente
5. Em **Domains**, adicione o domínio ou use o subdomínio gerado
6. **Deploy** ✅

### Opção 2 — Docker Image direta
Se preferir buildar localmente e fazer push para o Docker Hub:
```bash
docker build -t seu-usuario/kokoro-tts:latest .
docker push seu-usuario/kokoro-tts:latest
```
No Easypanel → **Create Service → App → Docker Image**

---

## Endpoints

| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/health` | Healthcheck |
| GET | `/voices` | Lista vozes disponíveis |
| POST | `/tts` | Gera áudio |

### Exemplo de chamada

```bash
curl -X POST http://SEU-DOMINIO/tts \
  -H "Content-Type: application/json" \
  -d '{"text": "Olá! Como posso te ajudar hoje?", "voice": "pf_dora", "speed": 1.0}' \
  --output resposta.wav
```

### Body do POST /tts

```json
{
  "text": "Texto a ser falado",
  "voice": "pf_dora",   // pf_dora | pm_alex | pm_santa
  "speed": 1.0          // 0.5 a 2.0
}
```

---

## Vozes PT-BR disponíveis

| ID | Gênero |
|----|--------|
| `pf_dora` | Feminino |
| `pm_alex` | Masculino |
| `pm_santa` | Masculino (alternativo) |

---

## Integração com seu agente

No seu agente conversacional, após gerar o texto de resposta:

```python
import httpx

async def text_to_speech(text: str) -> bytes:
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            "http://kokoro-tts:8000/tts",  # nome do serviço no Easypanel
            json={"text": text, "voice": "pf_dora"}
        )
        return response.content  # bytes do WAV
```

---

## Observações para CPU (2 vCPU / 8GB)

- Latência esperada: **~1-3 segundos** por frase curta (10-20 palavras)
- Para reduzir latência, **quebre o texto por sentença** e transmita em streaming
- O modelo ocupa ~1GB de RAM após carregado
- Com 2 workers, suporta ~2 requests simultâneos sem degradação
- O modelo é baixado do HuggingFace no primeiro start (~330MB); use o volume `hf_cache` para persistir
