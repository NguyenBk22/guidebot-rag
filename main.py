from pathlib import Path
import sys

from cleaner import clean_article
from fetch_articles import fetch_articles
from upload import upload_articles


OUTPUT_DIR = Path("articles")


def main():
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



    print(f"Saved {len(local_records)} files, skipped {skipped} drafts")
    
    counts = upload_articles(local_records) 
    if counts["failed"]:
        sys.exit(1)

if __name__ == "__main__":
    main()