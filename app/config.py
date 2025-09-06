import os

DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:root@localhost/dalai-llama")
SQLALCHEMY_DATABASE_URI = DATABASE_URL  # Assign it here
DEFAULT_OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
TTS_DEFAULT_MODEL = "pyttsx3"
STT_DEFAULT_MODEL = "whisper-1"
SESSION_TIMEOUT_SECONDS = 180  # 3 minutes
OLLAMA_SERVER_URL = os.getenv("OLLAMA_SERVER_URL", "http://localhost:11434")