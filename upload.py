import hashlib
import math
import time

from google import genai

from config import API_KEY, STORE_DISPLAY_NAME

CHUNK_SIZE = 300
CHUNK_OVERLAP = 30


def get_store(client):
    """Return the name of the store with our display name, creating it if necessary."""
    for store in client.file_search_stores.list():
        if store.display_name == STORE_DISPLAY_NAME:
            return store.name
    store = client.file_search_stores.create(
        config={"display_name": STORE_DISPLAY_NAME})
    return store.name


def get_meta(article):
    """Return a stored document's custom metadata as a dictionary."""
    return {m.key: m.string_value for m in article.custom_metadata or []}


def get_remote_article(client, store):
    """Return the documents in the store, grouped by article_id."""
    remote = {}
    for article in client.file_search_stores.documents.list(parent=store):
        article_id = get_meta(article).get("article_id")
        remote.setdefault(article_id, []).append(article)
    return remote


def upload_file(client, store, record, digest):
    """Upload one file, wait for indexing and return the new document name."""
    op = client.file_search_stores.upload_to_file_search_store(
        file_search_store_name=store,
        file=str(record["path"]),
        config={
            "display_name": record["filename"],
            "mime_type": "text/markdown",
            "custom_metadata": [
                {"key": "article_id", "string_value": str(record["article_id"])},
                {"key": "sha256", "string_value": digest},
                {"key": "source_url", "string_value": record["source_url"]},
            ],
            "chunking_config": {"white_space_config": {
                "max_tokens_per_chunk": CHUNK_SIZE,
                "max_overlap_tokens": CHUNK_OVERLAP,
            }},
        },
    )
    while not op.done:
        time.sleep(1)
        op = client.operations.get(op)
    if op.error:
        raise RuntimeError(op.error)
    return op.response.document_name


def sync_kb(client, store, local_record, remote_docs):
    """Sync one local article with the store.
    Returns "added", "updated" or "skipped".
    """
    digest = hashlib.sha256(local_record["content"].encode("utf-8")).hexdigest()

    # A failed copy doesn't count, so broken uploads are redone and cleaned up
    keep = next((d.name for d in remote_docs
                 if get_meta(d).get("sha256") == digest
                 and not str(d.state).endswith("FAILED")), None)

    if keep:
        result = "skipped"
    else:
        keep = upload_file(client, store, local_record, digest)
        result = "updated" if remote_docs else "added"

    # Delete every other copy of this article (old versions and duplicates)
    for old in remote_docs:
        if old.name != keep:
            client.file_search_stores.documents.delete(
                name=old.name, config={"force": True})
    return result


def upload_articles(local_records):
    """Sync all articles, print a run summary and return the counts."""
    client = genai.Client(api_key=API_KEY)
    store = get_store(client)
    print("Finding the store and listing uploaded documents...", flush=True)
    print(f"Store: {STORE_DISPLAY_NAME} ({store})", flush=True)
    remote = get_remote_article(client, store)
    counts = {"added": 0, "updated": 0, "skipped": 0, "failed": 0}
    chunks = 0

    for local_record in local_records:
        remote_docs = remote.get(str(local_record["article_id"]), [])
        number = local_records.index(local_record) + 1
        total = len(local_records)
        progress = f"[{number}/{total}]"
        filename = local_record["filename"]
        print(f"{progress} processing {filename}", flush=True)
        try:
            result = sync_kb(client, store, local_record, remote_docs)
            counts[result] += 1
            if result != "skipped":
                # Estimate the chunk count (about 4 characters per token)
                tokens = len(local_record["content"]) / 4
                chunks += max(1, math.ceil(
                    (tokens - CHUNK_OVERLAP) / (CHUNK_SIZE - CHUNK_OVERLAP)))
        except Exception as exc:
            print(f"ERROR {local_record['article_id']}: {exc}", flush=True)
            counts["failed"] += 1

    print(f"RUN_SUMMARY: added={counts['added']}, updated={counts['updated']}, "
          f"skipped={counts['skipped']}, failed={counts['failed']}, "
          f"files_embedded={counts['added'] + counts['updated']}, "
          f"estimated_chunks={chunks}", flush=True)
    return counts