import os

DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:root@localhost/dalai-llama")
DEFAULT_OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
TTS_DEFAULT_MODEL = "pyttsx3"
STT_DEFAULT_MODEL = "whisper-1"
SESSION_TIMEOUT_SECONDS = 180  # 3 minutes
