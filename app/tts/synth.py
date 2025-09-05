import io, os, uuid, base64, subprocess, pyttsx3
import platform

if platform.system() != "Windows":
    import fcntl  # Only import on Linux/macOS


def synthesize_speech(text: str, model="pyttsx3", save_file: str = None):
    temp_wav = f"tts_{uuid.uuid4().hex}.wav"

    if model == "pyttsx3":
        engine = pyttsx3.init()
        engine.save_to_file(text, temp_wav)
        engine.runAndWait()
        engine.stop()
    else:
        # Placeholder for Veena / other TTS
        engine = pyttsx3.init()
        engine.save_to_file(text, temp_wav)
        engine.runAndWait()
        engine.stop()

    cmd = ["ffmpeg", "-y", "-i", temp_wav, "-ar", "8000", "-ac", "1", "-f", "mulaw", "pipe:1"]
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)

    chunks = []
    all_bytes = b""
    chunk_size = 320
    while True:
        chunk = process.stdout.read(chunk_size)
        if not chunk: break
        chunks.append(base64.b64encode(chunk).decode("utf-8"))
        all_bytes += chunk

    process.stdout.close()
    process.wait()
    if save_file:
        with open(save_file, "wb") as f: f.write(all_bytes)
    os.remove(temp_wav)
    return chunks
