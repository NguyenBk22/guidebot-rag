import os
from dotenv import load_dotenv

load_dotenv()

def require_env(name):
    value = os.getenv(name)
    if not value:
        raise ValueError(f"{name} is missing from .env")
    return value

# Help Center articles endpoint
ARTICLES_BASE_URL = require_env("ARTICLES_BASE_URL")

# Max retries for fetch api
MAX_RETRIES = int(require_env("MAX_RETRIES"))

# Gemini API key for chatbot
GEMINI_API_KEY = require_env("GEMINI_API_KEY")
