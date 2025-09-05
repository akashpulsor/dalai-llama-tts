# stt/transcribe.py
import io
import os
import uuid
import base64
import subprocess
import openai
from ..config import STT_DEFAULT_MODEL, DEFAULT_OPENAI_API_KEY
from faster_whisper import WhisperModel
try:
    import whisper
except ImportError:
    whisper = None
    print("[STT] whisper module not installed. Streaming partial transcription will not work.")


def mulaw_chunks_to_pcm16(chunks: list) -> bytes:
    """
    Converts a list of base64 µ-law chunks to 16kHz PCM WAV bytes.
    """
    raw_mulaw = b"".join([base64.b64decode(c) for c in chunks])
    temp_mulaw = f"temp_{uuid.uuid4().hex}.mulaw"
    temp_pcm = f"temp_{uuid.uuid4().hex}.wav"

    with open(temp_mulaw, "wb") as f:
        f.write(raw_mulaw)

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "mulaw",
            "-ar",
            "8000",
            "-ac",
            "1",
            "-i",
            temp_mulaw,
            "-ar",
            "16000",
            "-ac",
            "1",
            temp_pcm,
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    with open(temp_pcm, "rb") as f:
        pcm_bytes = f.read()

    os.remove(temp_mulaw)
    os.remove(temp_pcm)
    return pcm_bytes


def transcribe_audio(chunks: list, api_key: str = DEFAULT_OPENAI_API_KEY) -> str:
    """
    Transcribe full audio chunks using OpenAI Whisper API.
    """
    pcm_bytes = mulaw_chunks_to_pcm16(chunks)
    audio_file = io.BytesIO(pcm_bytes)
    audio_file.name = "audio.wav"

    openai.api_key = api_key
    try:
        response = openai.audio.transcriptions.create(
            model=STT_DEFAULT_MODEL,
            file=audio_file
        )
        return response.text
    except Exception as e:
        raise RuntimeError(f"[STT] OpenAI transcription failed: {e}")


# --- Whisper partial streaming (CPU-friendly) ---
if whisper:
    whisper_model = WhisperModel("small", device="cpu")  # CPU-friendly small model

    async def transcribe_stream_partial(audio_buffer: bytes, interval: float = 0.5):
        """
        Async generator to yield partial transcription text from a PCM audio buffer.
        `interval` is in seconds (default 0.5s).
        """
        try:
            chunk_size = int(16000 * interval)  # 16kHz PCM
            start = 0
            while start < len(audio_buffer):
                end = start + chunk_size
                partial_bytes = audio_buffer[start:end]

                if not partial_bytes:
                    break

                audio_file = io.BytesIO(partial_bytes)
                audio_file.name = "partial.wav"

                result = whisper_model.transcribe(audio_file, language="en", verbose=False)
                text = result.get("text", "")
                if text.strip():
                    yield text.strip()
                start = end
        except Exception as e:
            yield f"[STT] Error in partial transcription: {e}"
