"""Main orchestration logic."""

from __future__ import annotations

import random
import time
from typing import Dict, Optional, Tuple

from . import config
from .ai_content import AIContentGenerator
from .cookies import has_required_auth
from .quota import can_perform_action, increment_quota, reset_daily_quota_if_needed
from .storage import (
    append_dm_log,
    append_interaction,
    load_accounts,
    load_interact_history,
    load_sent_history,
    load_targets,
    save_accounts,
)
from .twitter_api import TwitterAPIClient
from .utils import extract_tweet_id, random_sleep
from .web_bot import XWebBot


class XAutoBot:
    def __init__(self):
        self.accounts = load_accounts()
        if reset_daily_quota_if_needed(self.accounts):
            save_accounts(self.accounts)
        self.sent_set = load_sent_history()
        self.interact_set = load_interact_history()
        self.ai = AIContentGenerator()
        self.targets = load_targets(sent_set=self.sent_set)

    def _choose_account(self) -> Tuple[Optional[str], Optional[Dict]]:
        candidates = []
        for name, data in self.accounts.items():
            if int(data.get("level", 2)) == 0:
                continue
            if not has_required_auth(data):
                continue
            if can_perform_action(data, "dm"):
                candidates.append((name, data))
        if not candidates:
            print("No account has available DM quota and required cookies.")
            return None, None
        return random.choice(candidates)

    def _save_quota(self, account_name: str, action: str) -> None:
        increment_quota(self.accounts[account_name], action)
        save_accounts(self.accounts)

    def _perform_extra_actions(
        self,
        bot: XWebBot,
        account_name: str,
        target_handle: str,
        tweet_url: Optional[str] = None,
    ) -> None:
        account_data = self.accounts[account_name]
        tweet_id = extract_tweet_id(tweet_url)
        tweet_key = str(tweet_id) if tweet_id else ""

        if (
            tweet_id
            and tweet_key not in self.interact_set
            and random.random() < config.PROB_LIKE_AFTER_DM
            and can_perform_action(account_data, "like")
        ):
            random_sleep(20, 60)
            liked = False
            try:
                liked = TwitterAPIClient(account_data).like_tweet(tweet_id)
            except Exception as exc:
                print(f"API like unavailable, using web fallback: {exc}")

            if not liked and tweet_url:
                liked = bot.like_tweet_web(tweet_url)

            if liked:
                print(f"Liked tweet {tweet_id}.")
                self._save_quota(account_name, "like")
                append_interaction(tweet_key, "like", account_name)
                self.interact_set.add(tweet_key)

        if random.random() < config.PROB_FOLLOW_AFTER_DM and can_perform_action(account_data, "follow"):
            random_sleep(30, 70)
            if bot.follow_user_web(target_handle):
                print(f"Followed @{target_handle}.")
                self._save_quota(account_name, "follow")

        if random.random() < config.PROB_COMMENT_AFTER_DM and can_perform_action(account_data, "comment"):
            random_sleep(40, 90)
            if not tweet_url:
                tweet_url = bot.get_latest_tweet_link(target_handle)
                tweet_id = extract_tweet_id(tweet_url)
                tweet_key = str(tweet_id) if tweet_id else ""

            if tweet_url and tweet_key not in self.interact_set:
                tweet_text = bot.get_tweet_text(tweet_url)
                comment = self.ai.generate_comment(tweet_text)
                if bot.comment_tweet_web(tweet_url, comment):
                    print(f"Commented: {comment[:60]}")
                    self._save_quota(account_name, "comment")
                    append_interaction(tweet_key or tweet_url, "comment", account_name)
                    self.interact_set.add(tweet_key or tweet_url)

    def run_once(self, max_targets: int = 15) -> None:
        if not self.targets:
            print("No targets to process.")
            return

        processed = 0
        attempted = 0

        for target in self.targets:
            if processed >= max_targets:
                break

            if attempted > 0 and attempted % config.BATCH_SIZE == 0:
                rest_min = random.uniform(config.BATCH_REST_MINUTES, config.BATCH_REST_MAX_MINUTES)
                print(f"Batch rest for {rest_min:.1f} minutes.")
                time.sleep(rest_min * 60)

            account_name, account_data = self._choose_account()
            if not account_name or not account_data:
                break

            attempted += 1
            handle = target["handle"]
            bio = target.get("bio", "")
            print(f"\n[{account_name}] Processing @{handle}")

            try:
                with XWebBot(account_name, account_data) as web_bot:
                    level = int(account_data.get("level", 2))
                    is_following = web_bot.is_following_me(handle)
                    if level == 1 and not is_following:
                        print(f"Skip @{handle}: level 1 account only DMs followers.")
                        append_dm_log(handle, account_name, "skipped", "not_following_me")
                        continue
                    if level == 2 and not is_following:
                        print(f"@{handle} is not following this account; trying with old-account policy.")

                    latest_tweet_url = web_bot.get_latest_tweet_link(handle)
                    latest_tweet_text = web_bot.get_tweet_text(latest_tweet_url) if latest_tweet_url else ""
                    dm_text = self.ai.generate_dm(handle, bio, latest_tweet_text)
                    print(f"DM preview: {dm_text[:100]}")

                    if web_bot.send_dm(handle, dm_text):
                        self.sent_set.add(handle)
                        append_dm_log(handle, account_name, "sent", dm_text[:200])
                        self._save_quota(account_name, "dm")
                        processed += 1
                        self._perform_extra_actions(web_bot, account_name, handle, latest_tweet_url)

                        delay = random.uniform(*config.DM_DELAY_RANGE)
                        print(f"Main delay {delay:.1f} seconds.")
                        time.sleep(delay)
                    else:
                        append_dm_log(handle, account_name, "failed", "send_dm_returned_false")
                        time.sleep(random.uniform(10, 20))
            except Exception as exc:
                print(f"Error while processing @{handle}: {exc}")
                append_dm_log(handle, account_name, "failed", str(exc)[:200])
                time.sleep(15)

        print(f"\nRun finished. Successful DMs: {processed}")
