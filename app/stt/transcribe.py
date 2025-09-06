# stt/transcribe.py
import io
import os
import uuid
import base64
import subprocess
from ..config import STT_DEFAULT_MODEL, DEFAULT_OPENAI_API_KEY

# Optional imports
try:
    import openai
except ImportError:
    openai = None

try:
    from faster_whisper import WhisperModel
    FASTER_WHISPER_AVAILABLE = True
except ImportError:
    FASTER_WHISPER_AVAILABLE = False

# Load Whisper model once if available
whisper_model = WhisperModel("small", device="cpu") if FASTER_WHISPER_AVAILABLE else None


def mulaw_chunks_to_pcm16(chunks: list) -> bytes:
    """Converts µ-law base64 chunks to PCM16 WAV bytes (16kHz)."""
    raw_mulaw = b"".join([base64.b64decode(c) for c in chunks])
    temp_mulaw = f"temp_{uuid.uuid4().hex}.mulaw"
    temp_pcm = f"temp_{uuid.uuid4().hex}.wav"

    with open(temp_mulaw, "wb") as f:
        f.write(raw_mulaw)

    subprocess.run(
        ["ffmpeg", "-y", "-f", "mulaw", "-ar", "8000", "-ac", "1",
         "-i", temp_mulaw, "-ar", "16000", "-ac", "1", temp_pcm],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    with open(temp_pcm, "rb") as f:
        pcm_bytes = f.read()

    os.remove(temp_mulaw)
    os.remove(temp_pcm)
    return pcm_bytes


def transcribe_audio(chunks: list, model_type: str = "openai", api_key: str = None) -> str:
    """
    Transcribe full audio chunks.
    model_type: "openai" or "whisper"
    """
    api_key = api_key or DEFAULT_OPENAI_API_KEY

    if model_type.lower() == "openai":
        if not openai:
            raise RuntimeError("[STT] openai package not installed")
        pcm_bytes = mulaw_chunks_to_pcm16(chunks)
        audio_file = io.BytesIO(pcm_bytes)
        audio_file.name = "audio.wav"
        openai.api_key = api_key
        try:
            response = openai.audio.transcriptions.create(model=STT_DEFAULT_MODEL, file=audio_file)
            return response.text
        except Exception as e:
            raise RuntimeError(f"[STT] OpenAI transcription failed: {e}")

    elif model_type.lower() == "whisper":
        if not FASTER_WHISPER_AVAILABLE or not whisper_model:
            raise RuntimeError("[STT] faster-whisper not installed. Run: pip install faster-whisper")
        pcm_bytes = mulaw_chunks_to_pcm16(chunks)
        temp_file = f"temp_{uuid.uuid4().hex}.wav"
        try:
            with open(temp_file, "wb") as f:
                f.write(pcm_bytes)
            segments, _ = whisper_model.transcribe(temp_file, language="en")
            return "".join([seg.text for seg in segments])
        finally:
            if os.path.exists(temp_file):
                os.remove(temp_file)

    else:
        raise ValueError("[STT] Invalid model_type. Choose 'openai' or 'whisper'")


# --- Whisper partial streaming ---
if FASTER_WHISPER_AVAILABLE and whisper_model:
    async def transcribe_stream_partial(audio_buffer: bytes, interval: float = 0.5):
        """
        Async generator for partial transcription using Whisper.
        interval: seconds per chunk
        """
        chunk_size = int(16000 * interval)  # 16kHz PCM
        start = 0
        while start < len(audio_buffer):
            end = start + chunk_size
            partial_bytes = audio_buffer[start:end]
            if not partial_bytes:
                break

            temp_file = f"temp_partial_{uuid.uuid4().hex}.wav"
            try:
                with open(temp_file, "wb") as f:
                    f.write(partial_bytes)
                segments, _ = whisper_model.transcribe(temp_file, language="en")
                text = "".join([seg.text for seg in segments]).strip()
                if text:
                    yield text
            finally:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
            start = end
