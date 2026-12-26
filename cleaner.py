"""Convert Zendesk article HTML into clean Markdown."""
import re

import nh3
from bs4 import BeautifulSoup
from markdownify import markdownify
from slugify import slugify

# Anything not listed is stripped; this removes inline styles and editor noise
ALLOWED_TAGS = {
    "p", "br", "hr", "h1", "h2", "h3", "h4", "h5", "h6",
    "ul", "ol", "li", "blockquote", "pre", "code",
    "table", "thead", "tbody", "tr", "th", "td",
    "a", "img", "strong", "em",
}
ALLOWED_ATTRS = {"a": {"href"}, "img": {"src", "alt"}, "code": {"class"}}


def videos_to_links(html: str) -> str:
    """Replace embedded players with plain links so they survive cleaning."""
    soup = BeautifulSoup(html, "html.parser")
    for frame in soup.find_all("iframe"):
        src = frame.get("src")
        if not src:
            continue
        # Protocol-relative URLs do not work in a Markdown file
        if src.startswith("//"):
            src = f"https:{src}"

        # Reconstruct YouTube links from embed URLs
        match = re.search(r"(?:youtube\.com|youtube-nocookie\.com)/embed/([\w-]{11})", src)
        if match:
            src = f"https://www.youtube.com/watch?v={match.group(1)}"
        paragraph = soup.new_tag("p")
        link = soup.new_tag("a", href=src)
        link.string = "Watch video"
        paragraph.append(link)
        frame.replace_with(paragraph)
    return str(soup)


def callouts_to_quotes(html: str) -> str:
    """Turn one-column callout tables into blockquotes, keeping their formatting."""
    soup = BeautifulSoup(html, "html.parser")
    for table in soup.find_all("table"):
        # Only one cell per row means it is a note box, not real tabular data
        rows = table.find_all("tr")
        if not rows or any(len(r.find_all(["td", "th"], recursive=False)) != 1 for r in rows):
            continue
        quote = soup.new_tag("blockquote")
        for row in rows:
            cell = row.find(["td", "th"], recursive=False)
            block = soup.new_tag("div")
            # Move the children (not just text) so links and bold survive
            # list() is needed because moving changes cell.contents
            for child in list(cell.contents):
                block.append(child)
            quote.append(block)
        table.replace_with(quote)
    return str(soup)


def html_to_markdown(html: str) -> str:
    """Convert HTML to Markdown, handling videos and callouts."""
    # Videos go first, because the sanitizer would delete iframes
    clean_html = nh3.clean(
        videos_to_links(html or ""),
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRS,
        clean_content_tags={"script", "style"},
        link_rel=None,
    )
    # Runs after sanitizing: the <div> wrappers it adds would otherwise be stripped
    md = markdownify(callouts_to_quotes(clean_html), heading_style="ATX", bullets="-")
    md = md.replace("\xa0", " ")
    return re.sub(r"\n{3,}", "\n\n", md).strip()


def clean_article(article: dict) -> tuple[str, str]:
    """Return (filename, Markdown content) for one article. Writes nothing."""
    title = article.get("title") or "Untitled"
    url = article.get("html_url") or ""
    body = (article.get("body") or "").strip()
    if not body:
        print(f"WARNING empty body: {title}")
    body_md = html_to_markdown(article.get("body") or "")

    content = f"# {title}\n\nArticle URL: {url}\n\n{body_md}\n"
    # The article ID keeps filenames unique even if two titles match
    slug = slugify(title, max_length=80) or "article"
    return f"{article['id']}-{slug}.md", content