from datetime import datetime, timedelta, timezone

import requests

from config import GIST_ID, GITHUB_TOKEN

VN_TZ = timezone(timedelta(hours=7))


def save_log(counts, seconds):
    """Add this run's result to the top of the Gist."""
    if not GIST_ID or not GITHUB_TOKEN:
        print("GIST_ID or GITHUB_TOKEN not set, skipping gist upload")
        return
    line = (f"{datetime.now(VN_TZ):%Y-%m-%d %H:%M:%S} (UTC+7) "
            f"added={counts['added']} updated={counts['updated']} "
            f"skipped={counts['skipped']} failed={counts['failed']} "
            f"took={seconds:.2f}s\n")
    url = f"https://api.github.com/gists/{GIST_ID}"
    headers = {"Authorization": f"Bearer {GITHUB_TOKEN}"}
    response = requests.get(url, headers=headers, timeout=30)
    response.raise_for_status()
    old = response.json()["files"].get("job_log.txt", {}).get("content", "")
    requests.patch(url, headers=headers, timeout=30,
                   json={"files": {"job_log.txt": {"content": line + old}}}
                   ).raise_for_status()
