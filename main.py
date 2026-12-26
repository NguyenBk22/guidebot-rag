import sys
import time


from cleaner import clean_article
from fetch_articles import fetch_articles
from save_log import save_log
from upload import upload_articles
from pathlib import Path
from datetime import datetime, timedelta, timezone


OUTPUT_DIR = Path("articles")
VN_TZ = timezone(timedelta(hours=7))

def main():
    start = time.monotonic()
    print(f"Job started at {datetime.now(VN_TZ):%Y-%m-%d %H:%M:%S} (UTC+7)", flush=True)
    OUTPUT_DIR.mkdir(exist_ok=True)
    local_records = []
    skipped = 0

    for article in fetch_articles():
        if article.get("draft"):
            skipped += 1
            continue

        filename, content = clean_article(article)
       
        path = OUTPUT_DIR / filename
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

        local_records.append({ 
            "article_id": article["id"],
            "filename": filename,
            "path": path,
            "content": content,
            "source_url": article.get("html_url") or "",
        })

    
    counts = upload_articles(local_records) 
    end = time.monotonic()
    print(f"Job completed at {datetime.now(VN_TZ):%Y-%m-%d %H:%M:%S} (UTC+7), took {end - start:.2f} seconds")
    save_log(counts, end - start)
    if counts["failed"]:
        sys.exit(1)

if __name__ == "__main__":
    main()