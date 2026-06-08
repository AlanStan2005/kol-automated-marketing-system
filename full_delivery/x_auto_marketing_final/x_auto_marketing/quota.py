"""Daily account quota logic."""

from __future__ import annotations

from datetime import datetime
from typing import Dict

from . import config


def reset_daily_quota_if_needed(accounts: Dict) -> bool:
    changed = False
    today = datetime.now().date().isoformat()
    for data in accounts.values():
        data.setdefault("level", 2)
        data.setdefault("created_at", today)
        quota = data.setdefault("quota", {})
        if quota.get("date") != today:
            quota.clear()
            quota.update(
                {
                    "date": today,
                    "dm_sent": 0,
                    "likes": 0,
                    "comments": 0,
                    "follows": 0,
                }
            )
            changed = True
    return changed


def get_account_daily_limit(account_level: int, action: str) -> int:
    base = {
        "dm": config.DAILY_DM_LIMIT_NORMAL,
        "like": config.DAILY_LIKE_LIMIT_NORMAL,
        "comment": config.DAILY_COMMENT_LIMIT_NORMAL,
        "follow": config.DAILY_FOLLOW_LIMIT_NORMAL,
    }[action]
    if account_level == 0:
        return 0 if action in ("dm", "comment") else int(base * 0.2)
    if account_level == 1:
        return int(base * 0.5) if action == "dm" else int(base * 0.6)
    return base


def used_quota(account_data: Dict, action: str) -> int:
    quota = account_data.get("quota", {})
    fields = {
        "dm": "dm_sent",
        "like": "likes",
        "comment": "comments",
        "follow": "follows",
    }
    return int(quota.get(fields[action], 0))


def can_perform_action(account_data: Dict, action: str) -> bool:
    level = int(account_data.get("level", 2))
    return used_quota(account_data, action) < get_account_daily_limit(level, action)


def increment_quota(account_data: Dict, action: str) -> None:
    quota = account_data.setdefault("quota", {})
    fields = {
        "dm": "dm_sent",
        "like": "likes",
        "comment": "comments",
        "follow": "follows",
    }
    field = fields[action]
    quota[field] = int(quota.get(field, 0)) + 1
