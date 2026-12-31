import os
from dotenv import load_dotenv

load_dotenv()


def get_text(name: str, default: str) -> str:
    return (os.getenv(name) or "").strip() or default


def get_number(name, default, minimum, maximum):
    raw = get_text(name, "")
    if not raw:
        return default
    try:
        value = float(raw)
    except ValueError:
        raise ValueError(f"{name} must be a number, got '{raw}'") from None
    if not minimum <= value <= maximum:
        raise ValueError(f"{name} must be between {minimum} and {maximum}, got {raw}")
    return value


DB_NAME = os.getenv("DB_NAME")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_USER = os.getenv("DB_USER")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")

LLM_PROVIDER = get_text("LLM_PROVIDER", "ollama").lower()
# Seconds. When unset, each provider uses its own default.
LLM_TIMEOUT = get_number("LLM_TIMEOUT", None, 1, 600)

OLLAMA_URL = get_text("OLLAMA_URL", "http://localhost:11434/api/chat")
OLLAMA_MODEL = get_text("OLLAMA_MODEL", "qwen2.5:7b")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = get_text("GEMINI_MODEL", "gemini-helium")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = get_text("GROQ_MODEL", "openai/gpt-oss-20b")

APP_API_KEY = get_text("APP_API_KEY", "")
if APP_API_KEY and len(APP_API_KEY) < 32:
    raise ValueError("APP_API_KEY must be at least 32 characters")

#for gmail related:
GOOGLE_CLIENT_ID= os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET= os.getenv("GOOGLE_CLIENT_SECRET")
GOOGLE_REDIRECT_URI= os.getenv("GOOGLE_REDIRECT_URI")
TOKEN_ENCRYPTION_KEY = get_text("TOKEN_ENCRYPTION_KEY", "")
# Unset means emails are synced only on request.
SYNC_INTERVAL_MINUTES = get_number("SYNC_INTERVAL_MINUTES", None, 1, 1440)

REVIEW_THRESHOLD = get_number("REVIEW_THRESHOLD", 0.8, 0, 1)

LOG_LEVEL = get_text("LOG_LEVEL", "INFO").upper()
if LOG_LEVEL not in ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"):
    raise ValueError(f"LOG_LEVEL must be DEBUG, INFO, WARNING or ERROR, got '{LOG_LEVEL}'")