"""Thin wrapper around twitter-api-client."""

from __future__ import annotations

from typing import Mapping

from .cookies import api_cookies


class TwitterAPIClient:
    def __init__(self, account_data: Mapping):
        cookies = api_cookies(account_data)
        if not cookies.get("auth_token") or not cookies.get("ct0"):
            raise ValueError("auth_token and ct0 are required for twitter-api-client.")

        try:
            from twitter.account import Account
        except Exception as exc:
            raise RuntimeError("Install twitter-api-client before using API actions.") from exc

        self.account = Account(cookies=cookies)

    def like_tweet(self, tweet_id: int) -> bool:
        try:
            self.account.like(tweet_id=tweet_id)
            return True
        except Exception as exc:
            print(f"API like failed: {exc}")
            return False

    def retweet_tweet(self, tweet_id: int) -> bool:
        try:
            self.account.retweet(tweet_id=tweet_id)
            return True
        except Exception as exc:
            print(f"API retweet failed: {exc}")
            return False

    def follow_user(self, user_id: int) -> bool:
        try:
            self.account.follow(user_id=user_id)
            return True
        except Exception as exc:
            print(f"API follow failed: {exc}")
            return False
