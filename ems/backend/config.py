import os
from dotenv import load_dotenv

load_dotenv()

# Put your real Neon URL in .env as DB_URL
DB_URL = os.getenv("DB_URL", "").strip()

# JWT secret
JWT_SECRET = os.getenv("JWT_SECRET", "super-secret-dev-key")

# Ollama host, e.g. "http://localhost:11434"
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
