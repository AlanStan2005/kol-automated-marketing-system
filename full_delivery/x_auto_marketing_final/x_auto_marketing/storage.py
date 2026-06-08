"""JSON and CSV persistence."""

from __future__ import annotations

import csv
import json
import random
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Set

from . import config
from .utils import ensure_parent, extract_handle


def load_accounts(path: Path = config.ACCOUNTS_FILE) -> Dict:
    if not path.exists():
        raise FileNotFoundError(
            f"Missing {path}. Copy accounts.example.json to data/accounts.json "
            "and fill cookies before running."
        )
    with path.open("r", encoding="utf-8") as file:
        accounts = json.load(file)
    if not isinstance(accounts, dict):
        raise ValueError("accounts.json must be a JSON object keyed by account name.")
    return accounts


def save_accounts(accounts: Dict, path: Path = config.ACCOUNTS_FILE) -> None:
    ensure_parent(path)
    with path.open("w", encoding="utf-8") as file:
        json.dump(accounts, file, indent=2, ensure_ascii=False)


def load_sent_history(path: Path = config.DM_LOG_FILE) -> Set[str]:
    if not path.exists():
        return set()
    sent = set()
    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames:
            for row in reader:
                handle = (row.get("handle") or row.get("Username") or row.get("username") or "").strip()
                status = (row.get("status") or row.get("Status") or "sent").strip().lower()
                if handle and status in {"sent", "success", "send_success", "发送成功"}:
                    sent.add(handle.lstrip("@"))
            return sent

    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.reader(file)
        next(reader, None)
        for row in reader:
            if row:
                sent.add(row[0].strip().lstrip("@"))
    return sent


def append_dm_log(handle: str, account_name: str, status: str, detail: str = "") -> None:
    path = config.DM_LOG_FILE
    ensure_parent(path)
    write_header = not path.exists() or path.stat().st_size == 0
    with path.open("a", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        if write_header:
            writer.writerow(["handle", "account", "status", "detail", "timestamp"])
        writer.writerow([handle, account_name, status, detail, datetime.now().isoformat(timespec="seconds")])


def load_interact_history(path: Path = config.INTERACT_LOG_FILE) -> Set[str]:
    if not path.exists():
        return set()
    seen = set()
    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.reader(file)
        next(reader, None)
        for row in reader:
            if row:
                seen.add(row[0])
    return seen


def append_interaction(tweet_id: str, action: str, account_name: str) -> None:
    path = config.INTERACT_LOG_FILE
    ensure_parent(path)
    write_header = not path.exists() or path.stat().st_size == 0
    with path.open("a", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        if write_header:
            writer.writerow(["tweet_id", "action", "account", "timestamp"])
        writer.writerow([tweet_id, action, account_name, datetime.now().isoformat(timespec="seconds")])


def load_targets(path: Path = config.TARGET_CSV, sent_set: Set[str] | None = None) -> List[Dict]:
    sent_set = sent_set or set()
    if not path.exists():
        print(f"Target file not found: {path}")
        return []

    targets = []
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            handle = extract_handle(row)
            if not handle or handle in sent_set:
                continue
            targets.append(
                {
                    "handle": handle,
                    "username": (row.get("Username") or row.get("Handle") or handle).strip(),
                    "bio": (row.get("Bio") or row.get("bio") or "").strip(),
                    "profile_url": (row.get("ProfileURL") or row.get("profile_url") or f"https://x.com/{handle}").strip(),
                    "raw": row,
                }
            )
    random.shuffle(targets)
    print(f"Loaded {len(targets)} unsent targets.")
    return targets
