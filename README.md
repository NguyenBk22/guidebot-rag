# guidebot-rag
 
A support bot that scrapes Help Center articles, converts them to Markdown, syncs them to a Gemini File Search store and answers questions with cited article URLs.
 
## Setup
 
Requires Python 3.12 (or Docker) and a Gemini API key from [AI Studio](https://aistudio.google.com).
 
```bash
git clone <repo-url>
cd guidebot-rag
pip install -r requirements.txt
cp .env.sample .env   # then set API_KEY
```
 
| Variable | Required | Default |
|---|---|---|
| `API_KEY` | yes | none |
| `ARTICLES_BASE_URL` | no | `https://support.optisigns.com` |
| `MAX_RETRIES` | no | `3` |
| `STORE_DISPLAY_NAME` | no | `Helpbot_kb1` |
 
## Run locally
 
```bash
python main.py                                   # scrape and upload
python chat.py "How do I add a YouTube video?"   # ask the bot
```
 
With Docker:
 
```bash
docker build -t guidebot-rag .
docker run -e API_KEY=your_key guidebot-rag                 # runs once, then exits
docker run -e API_KEY=your_key guidebot-rag chat.py "How do I add a YouTube video?"
```
 
## How it works
 
1. **Scrape:** reads all `en-us` articles from the Zendesk API, with retries, and skips drafts.
2. **Clean:** sanitizes the HTML and writes `articles/<id>-<slug>.md`. Headings, links and code blocks are kept, embedded videos become links and one-column callout tables become quotes.
3. **Sync:** compares a SHA-256 hash of each Markdown file with the hash stored in Gemini. Only new or changed articles are uploaded, and old copies are deleted.
 
Each run logs `added`, `updated`, `skipped`, `failed`, `files_embedded` and `estimated_chunks`. The chunk count is an estimate (about 4 characters per token). The job exits with code 1 if any upload fails.
 
## Chunking strategy
 
Gemini File Search splits each uploaded file using its whitespace chunking setting:
 
- **Chunk size:** up to 300 tokens, small enough that a chunk usually covers one step or topic, so retrieval returns less unrelated text.
- **Overlap:** 30 tokens (10%), so a sentence or step cut at a boundary still has some surrounding context.
- **Citations:** the article URL is stored as file metadata, so any retrieved chunk can be traced to its source, not only the first one.
- **Trade-off:** chunks are split by size, not by heading, so a long procedure or table can span several chunks.
 
## Daily job
 
The Docker image is deployed on Railway and scheduled to run once per day.
 
**Job logs:** [View daily job logs](https://gist.github.com/NguyenBk22/fb8de980dca718f5cb2a9d28e2951825)
 
## Sample answer
 
![Assistant answering "How do I add a YouTube video?"](screenshot/SanityTest.png)