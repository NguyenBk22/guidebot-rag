# guidebot-rag

Scrapes Help Center articles, converts them to Markdown, syncs them to a Gemini File Search store, and answers questions with cited URLs.

## Setup

Requires Python 3.12 (or Docker) and a Gemini API key from [AI Studio](https://aistudio.google.com).

```bash
git clone <repo-url>
cd guidebot-rag
pip install -r requirements.txt
cp .env.sample .env   # set API_KEY
```

**Env vars:** `API_KEY` (required), `ARTICLES_BASE_URL` (default: `[https://support.optisigns.com](https://support.optisigns.com)`), `MAX_RETRIES` (default: `3`), `STORE_DISPLAY_NAME` (default: `Helpbot_kb1`).

## Run locally

```bash
python main.py                                   # scrape and sync
python chat.py "How do I add a YouTube video?"   # ask a question
```

Or with Docker:

```bash
docker build -t guidebot-rag .
docker run -e API_KEY=your_key guidebot-rag
docker run -e API_KEY=your_key guidebot-rag chat.py "How do I add a YouTube video?"
```

## Chunking strategy

Uses Gemini File Search whitespace chunking:

- **300-token chunks:** Focused on one step/topic for cleaner retrieval.
- **30-token overlap (10%):** Preserves context across split boundaries.
- **Citations:** Article URL stored in file metadata for source tracing.
- **Trade-off:** Size-based splits can divide long procedures or tables.

## Daily job logs

[View daily job logs](https://gist.github.com/NguyenBk22/afe27f1932d9c5b74f28921499111163)

## Sample answer

![Assistant answering "How do I add a YouTube video?"](screenshot/SanityTest.png)

[Try the Assistant](https://ai.studio/apps/241a64b8-729b-419e-82f1-79d07574932a)