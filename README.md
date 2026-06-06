# Arabic Voice Agent — Local Pipeline

A fully on-premises Arabic voice agent prototype.  
Pipeline: Arabic WAV → ASR → Local LLM → Arabic TTS → Output WAV

## Quick Start

```bash
pip install -r requirements.txt
python main.py input.wav
```

> **Prerequisite:** [Ollama](https://ollama.com) must be running locally with the `phi3:mini` model pulled:
> ```bash
> ollama pull phi3:mini
> ```
> **espeak-ng** must be installed as a system dependency (see requirements.txt for links).

---

## Component Choices & Reasoning

### ASR — `faster-whisper` (base model)
- OpenAI Whisper architecture, re-implemented in CTranslate2 for faster CPU inference
- `int8` quantization reduces memory footprint significantly
- `language="ar"` forces Arabic decoding and avoids language detection overhead
- **Why not standard Whisper?** faster-whisper is 2–4× faster on CPU with the same accuracy

### LLM — `phi3:mini` via Ollama
- Smallest model that maintains coherent Arabic instruction-following
- Runs fully on CPU with modest RAM (~2.5 GB)
- Ollama provides a clean REST interface without complex llama.cpp setup
- System prompt is Arabic-only to reduce code-switching in responses
- **Why not a larger model?** Hardware constraint (integrated GPU, limited RAM)

### TTS — `espeak-ng`
- **Intended choice:** Coqui XTTS-v2 (highest quality Arabic TTS, fully local)
- **Actual choice:** espeak-ng — Coqui TTS has a broken build chain on Windows with Python 3.11+ (pydantic conflicts, missing CUDA binaries). espeak-ng is the fallback that is still 100% local
- **For production:** Replace with Coqui XTTS or [Silero TTS](https://github.com/snakers4/silero-models) for significantly better voice quality

---

## Where Does Latency Occur?

| Stage | Typical Time | Bottleneck |
|-------|-------------|------------|
| ASR (faster-whisper base, CPU) | 3–8s | Model load on first call + transcription |
| LLM (phi3:mini, CPU, 80 tokens) | 15–60s | Pure CPU inference, no GPU offload |
| TTS (espeak-ng) | < 1s | Negligible |
| **Total** | **~20–70s** | **LLM dominates** |

**Key observation:** The model load penalty hits only on the first call. In a long-running server, ASR and LLM models should be loaded once at startup and kept in memory.

---

## How Would You Make This Real-Time?

### Real-Time Calls (WebRTC / WebSocket)
1. Replace file-based input with a streaming audio buffer (e.g., PyAudio or WebRTC track)
2. Add Voice Activity Detection (VAD) — Silero VAD — to detect utterance boundaries
3. Switch ASR to streaming mode: faster-whisper supports `stream=True` for chunk-by-chunk transcription
4. Stream LLM tokens as they arrive (Ollama `stream: true`)
5. Pipe TTS output chunks to audio output in real time

### SIP Integration
- Use [Kamailio](https://www.kamailio.org/) or Asterisk as the SIP proxy
- Bridge SIP audio streams to a WebSocket server via `pjsua2` or `sofia-sip`
- The voice agent connects as a SIP UA and processes audio from the media stream

### LiveKit Integration (Preferred)
```
LiveKit Room → LiveKit Agent SDK (Python) → ASR → LLM → TTS → LiveKit Room
```
- LiveKit Agent SDK handles audio I/O, VAD, and turn detection natively
- Replace `transcribe(file)` with a LiveKit `AudioTrack` subscriber
- Use `agent.say(reply)` to stream TTS back into the room

---

## What Would Break at 10 Parallel Calls?

| Component | Failure Mode |
|-----------|-------------|
| **Ollama / LLM** | Single-instance Ollama queues requests serially — call 10 waits for calls 1–9. Latency multiplies linearly. |
| **faster-whisper** | Model loaded once per process; 10 processes = 10× RAM usage. May OOM on modest hardware. |
| **CPU inference** | No GPU → all 10 calls compete for CPU cores. Throughput collapses. |
| **File I/O** | `output.wav` is hardcoded — 10 concurrent calls overwrite each other. |

**Fixes for scale:**
- Run Ollama with `OLLAMA_NUM_PARALLEL=4` and load-balance across multiple instances
- Use a task queue (Celery + Redis) so calls are processed concurrently but not all at once
- Give each call a UUID-based output filename
- Move to GPU inference (even a single A10G handles ~10–20 concurrent small-LLM requests)

---

## Project Structure

```
sajeda-demo/
├── main.py          # Pipeline orchestration
├── asr.py           # faster-whisper transcription
├── llm.py           # Ollama LLM inference
├── tts.py           # espeak-ng TTS (local)
├── requirements.txt
└── README.md
```
