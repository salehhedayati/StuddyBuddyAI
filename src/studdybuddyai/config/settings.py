import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    def __init__(self):
        self.OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
        self.OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:8b")
        self.OLLAMA_TEMPERATURE = float(os.getenv("OLLAMA_TEMPERATURE", 0.9))
        self.MAX_RETRIES = int(os.getenv("MAX_RETRIES", 3))

settings = Settings()