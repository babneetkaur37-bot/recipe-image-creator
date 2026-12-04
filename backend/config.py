import os
from pathlib import Path
from dotenv import load_dotenv

# Search for .env file in multiple common locations
_BASE_DIR = Path(__file__).resolve().parent
_POSSIBLE_ENV_PATHS = [
    _BASE_DIR / ".env",
    _BASE_DIR.parent / ".env",
    _BASE_DIR.parent / "recipe-image-generator" / ".env",
]

for env_path in _POSSIBLE_ENV_PATHS:
    if env_path.exists():
        load_dotenv(dotenv_path=env_path)

# Configuration variables
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-image").strip()

GEMINI_API_BASE_URL = os.getenv("GEMINI_API_BASE_URL", "https://generativelanguage.googleapis.com/v1beta").rstrip("/")
GEMINI_API_REVISION = os.getenv("GEMINI_API_REVISION", "2026-05-20").strip()

REQUEST_TIMEOUT_SECONDS = float(os.getenv("REQUEST_TIMEOUT_SECONDS", "120.0"))
MAX_RECIPE_NAME_LENGTH = int(os.getenv("MAX_RECIPE_NAME_LENGTH", "120"))
MAX_INGREDIENTS_LENGTH = int(os.getenv("MAX_INGREDIENTS_LENGTH", "1500"))

PORT = int(os.getenv("PORT", "8000"))
HOST = os.getenv("HOST", "0.0.0.0")


def is_valid_api_key(key: str | None = None) -> bool:
    target_key = (key if key is not None else GEMINI_API_KEY).strip()
    return bool(target_key and target_key != "your_gemini_api_key_here")
