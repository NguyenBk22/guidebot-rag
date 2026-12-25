import time
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from config import ARTICLES_BASE_URL, MAX_RETRIES

# Fetch 100 articles per page to minimize requests
ARTICLES_PATH = f"{ARTICLES_BASE_URL}/api/v2/help_center/en-us/articles.json?per_page=100"


def fetch_articles() -> list[dict]:
    url: str | None = ARTICLES_PATH
    articles: list[dict] = []
    delay = 0.2  # Polite pause between pages

    # Retry transient errors and rate limits
    retry = Retry(
        total=MAX_RETRIES,
        backoff_factor=0.5,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
    )

    with requests.Session() as session:
        session.mount("https://", HTTPAdapter(max_retries=retry))
        session.mount("http://", HTTPAdapter(max_retries=retry))

        while url:
            response = session.get(url, timeout=30)
            response.raise_for_status()
            data = response.json()

            # Validate and collect articles from the current page
            page_articles = data.get("articles", [])
            if not isinstance(page_articles, list):
                raise ValueError("Expected 'articles' to be a list")

            articles.extend(page_articles)

            # Advance to the next page; stops when None
            url = data.get("next_page")

            if url and delay > 0:
                time.sleep(delay)

    return articles