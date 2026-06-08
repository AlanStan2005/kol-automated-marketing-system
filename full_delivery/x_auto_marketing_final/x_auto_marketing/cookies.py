"""Cookie normalization for DrissionPage and twitter-api-client."""

from __future__ import annotations

from typing import Dict, Iterable, List, Mapping


def _minimal_cookie(name: str, value: str) -> Dict:
    return {
        "domain": ".x.com",
        "hostOnly": False,
        "httpOnly": name == "auth_token",
        "name": name,
        "path": "/",
        "sameSite": "lax",
        "secure": True,
        "session": False,
        "value": value,
    }


def browser_cookies(account_data: Mapping) -> List[Dict]:
    cookies = account_data.get("cookies") or account_data.get("cookie") or []
    if isinstance(cookies, list) and cookies:
        return [dict(item) for item in cookies if item.get("name") and item.get("value")]

    built = []
    for name in ("auth_token", "ct0"):
        value = str(account_data.get(name, "")).strip()
        if value:
            built.append(_minimal_cookie(name, value))
    return built


def api_cookies(account_data: Mapping) -> Dict[str, str]:
    cookies = browser_cookies(account_data)
    result = {
        item["name"]: item["value"]
        for item in cookies
        if item.get("name") and item.get("value") and item.get("name") != "__cf_bm"
    }

    for name in ("auth_token", "ct0"):
        value = str(account_data.get(name, "")).strip()
        if value:
            result[name] = value
    return result


def has_required_auth(account_data: Mapping) -> bool:
    cookies = api_cookies(account_data)
    return bool(cookies.get("auth_token") and cookies.get("ct0"))
