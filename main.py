from pathlib import Path

from cleaner import clean_article
from fetch_articles import fetch_articles

OUTPUT_DIR = Path("articles")


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)
    saved = 0
    skipped = 0

    for article in fetch_articles():
        if article.get("draft"):
            skipped += 1
            continue

        filename, content = clean_article(article)
        (OUTPUT_DIR / filename).write_text(content, encoding="utf-8")
        saved += 1

    print(f"Saved {saved} files, skipped {skipped} drafts")


if __name__ == "__main__":
    main()