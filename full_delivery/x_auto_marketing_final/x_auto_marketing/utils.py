"""Small utility helpers."""

from __future__ import annotations

import random
import re
import time
from pathlib import Path
from typing import Iterable, Optional
from urllib.parse import urlparse


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def random_sleep(min_sec: float, max_sec: float) -> None:
    time.sleep(random.uniform(min_sec, max_sec))


def first_present(values: Iterable[object]) -> str:
    for value in values:
        if value is None:
            continue
        text = str(value).strip()
        if text:
            return text
    return ""


def extract_handle(row: dict) -> str:
    """Normalize a handle from common KOL CSV formats.

    Older reference CSV files use Username for @handle and Handle for display
    name. This helper prefers values that already look like @screen_name.
    """

    candidates = [
        row.get("Username"),
        row.get("Handle"),
        row.get("handle"),
        row.get("screen_name"),
        row.get("ProfileURL"),
        row.get("profile_url"),
    ]
    for raw in candidates:
        value = first_present([raw])
        if not value:
            continue
        if value.startswith("@"):
            return value[1:].strip()
        parsed = urlparse(value)
        if parsed.netloc and "x.com" in parsed.netloc:
            handle = parsed.path.strip("/").split("/")[0]
            if handle:
                return handle
        if "/" in value and "x.com" in value:
            handle = value.rstrip("/").split("/")[-1]
            if handle:
                return handle

    fallback = first_present([row.get("Handle"), row.get("Username")])
    fallback = fallback.lstrip("@").strip()
    if re.fullmatch(r"[A-Za-z0-9_]{1,15}", fallback):
        return fallback
    return ""


def extract_tweet_id(tweet_url: Optional[str]) -> Optional[int]:
    if not tweet_url:
        return None
    match = re.search(r"/status/(\d+)", tweet_url)
    if not match:
        return None
    return int(match.group(1))
