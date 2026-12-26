import os
from dotenv import load_dotenv

load_dotenv()

def require_env(name, default=None):
    value = os.getenv(name) or default
    if not value:
        raise ValueError(f"{name} is missing from environment")
    return value


# Help Center articles endpoint
ARTICLES_BASE_URL = require_env("ARTICLES_BASE_URL", "https://support.optisigns.com")

# Max retries for fetch api
MAX_RETRIES = int(require_env("MAX_RETRIES", "3"))

# Gemini API key for chatbot
API_KEY = require_env("API_KEY")

# Name of the Gemini File Search store
STORE_DISPLAY_NAME = require_env("STORE_DISPLAY_NAME", "Helpbot_kb1")

# GitHub Gist where the daily job log is published (optional)
GIST_ID = os.getenv("GIST_ID")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

# Model for chatbot
MODEL = require_env("MODEL", "gemini-3.8-flash-lite")