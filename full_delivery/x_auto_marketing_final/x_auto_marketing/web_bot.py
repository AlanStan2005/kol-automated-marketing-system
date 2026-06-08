"""DrissionPage based web automation."""

from __future__ import annotations

import os
import random
from pathlib import Path
from typing import Dict, List, Mapping, Optional

from . import config
from .cookies import browser_cookies
from .utils import random_sleep


class XWebBot:
    def __init__(self, account_name: str, account_data: Mapping, data_dir: Path = config.CHROME_DATA_DIR):
        self.account_name = account_name
        self.account_data = account_data
        self.profile_dir = Path(data_dir) / account_name
        self.profile_dir.mkdir(parents=True, exist_ok=True)
        self.cookies = browser_cookies(account_data)
        self.page = None
        self._init_driver()

    def _init_driver(self) -> None:
        try:
            from DrissionPage import ChromiumOptions, ChromiumPage
        except Exception as exc:
            raise RuntimeError("Install DrissionPage before running web automation.") from exc

        co = ChromiumOptions()
        co.set_user_data_path(str(self.profile_dir))
        co.set_argument("--no-first-run")
        co.set_argument("--no-default-browser-check")
        co.set_argument("--disable-blink-features=AutomationControlled")
        co.set_argument("--disable-features=ChromeWhatsNewUI,ChromeTips")
        co.set_argument(f"--user-agent={random.choice(config.USER_AGENTS)}")
        width, height = random.choice(config.VIEWPORT_SIZES)
        co.set_argument(f"--window-size={width},{height}")
        co.auto_port(True)

        self.page = ChromiumPage(addr_or_opts=co)
        try:
            self.page.run_js("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        except Exception:
            pass

        if self.cookies:
            self.page.set.cookies(self.cookies)
        self.page.get("https://x.com")
        random_sleep(2, 4)

    def close(self) -> None:
        if not self.page:
            return
        try:
            self.page.quit()
        except Exception:
            try:
                self.page.close()
            except Exception:
                pass

    def __enter__(self) -> "XWebBot":
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        self.close()

    def is_logged_in(self) -> bool:
        return bool(self.page.ele('xpath://a[@data-testid="AppTabBar_Profile_Link"]', timeout=3))

    def is_following_me(self, target_handle: str) -> bool:
        try:
            self.page.get(f"https://x.com/{target_handle}")
            random_sleep(2, 3)
            if self.page.ele('xpath://span[contains(text(),"Follows you")]', timeout=2):
                return True
            if self.page.ele('xpath://span[contains(text(),"follows you")]', timeout=1):
                return True
            if self.page.ele('xpath://span[contains(text(),"关注了你")]', timeout=1):
                return True
            return bool(self.page.ele('xpath://div[@data-testid="userFollowIndicator"]', timeout=1))
        except Exception:
            return False

    def _find_dm_button(self):
        dm_btn = self.page.ele('xpath://button[@data-testid="sendDMFromProfile"]', timeout=5)
        if dm_btn:
            return dm_btn

        dm_btn = self.page.ele('xpath://button[@aria-label="Message"]', timeout=2)
        if dm_btn:
            return dm_btn

        more_btn = self.page.ele('xpath://button[@data-testid="userActions"]', timeout=3)
        if not more_btn:
            return None

        more_btn.click()
        random_sleep(1, 1.5)
        return self.page.ele(
            'xpath://div[@role="menuitem"]//span[contains(text(),"Message") or contains(text(),"私信") or contains(text(),"Send")]',
            timeout=3,
        )

    def _find_dm_input(self):
        if self.page.ele("text:Get verified to message", timeout=1.5):
            return None
        if self.page.ele("text:认证", timeout=1.5):
            return None

        selectors = [
            'xpath://div[@data-testid="dmComposerTextInput"]',
            'xpath://*[@data-testid="dmComposerTextInput"]',
            'xpath://textarea[@data-testid="dm-composer-textarea"]',
            'xpath://textarea[@placeholder="Unencrypted message"]',
            'xpath://div[contains(@class,"DraftEditor")]//div[@role="textbox"]',
        ]
        for selector in selectors:
            element = self.page.ele(selector, timeout=2)
            if element:
                return element
        return None

    def send_dm(self, target_handle: str, message: str) -> bool:
        try:
            self.page.get(f"https://x.com/{target_handle}")
            random_sleep(2, 4)

            dm_btn = self._find_dm_button()
            if not dm_btn:
                print(f"DM button not found for @{target_handle}.")
                return False

            dm_btn.click()
            random_sleep(2, 3)

            msg_box = self._find_dm_input()
            if not msg_box:
                print(f"DM input not found for @{target_handle}.")
                return False

            msg_box.click()
            msg_box.input(message)
            random_sleep(1, 2)

            send_btn = self.page.ele('xpath://button[@data-testid="dmComposerSendButton"]', timeout=5)
            if not send_btn:
                send_btn = self.page.ele('xpath://div[@role="button"][@data-testid="dmComposerSendButton"]', timeout=3)
            if not send_btn:
                print(f"DM send button not found for @{target_handle}.")
                return False

            send_btn.click()
            random_sleep(2, 3)
            print(f"DM sent to @{target_handle}.")
            return True
        except Exception as exc:
            print(f"DM failed for @{target_handle}: {exc}")
            return False

    def like_tweet_web(self, tweet_url: str) -> bool:
        try:
            self.page.get(tweet_url)
            random_sleep(2, 3)
            if self.page.ele('xpath://button[@data-testid="unlike"]', timeout=1):
                return False
            like_btn = self.page.ele('xpath://button[@data-testid="like"]', timeout=3)
            if like_btn:
                like_btn.click()
                random_sleep(1, 2)
                return True
            return False
        except Exception:
            return False

    def follow_user_web(self, target_handle: str) -> bool:
        try:
            self.page.get(f"https://x.com/{target_handle}")
            random_sleep(2, 3)
            follow_btn = self.page.ele('xpath://*[@data-testid="followButton"]', timeout=3)
            if not follow_btn:
                return False
            text = (follow_btn.text or "").lower()
            if "following" in text or "正在关注" in text:
                return False
            follow_btn.click()
            random_sleep(1, 2)
            return True
        except Exception:
            return False

    def comment_tweet_web(self, tweet_url: str, comment: str) -> bool:
        try:
            self.page.get(tweet_url)
            random_sleep(3, 5)
            reply_box = self.page.ele('xpath://div[@data-testid="tweetTextarea_0"]', timeout=5)
            if not reply_box:
                reply_box = self.page.ele('xpath://div[@role="textbox"]', timeout=3)
            if not reply_box:
                return False

            reply_box.click()
            reply_box.input(comment)
            random_sleep(1, 2)

            submit = self.page.ele('xpath://button[@data-testid="tweetButtonInline"]', timeout=5)
            if submit:
                submit.click()
                random_sleep(2, 3)
                return True
            return False
        except Exception:
            return False

    def get_latest_tweet_link(self, target_handle: str) -> Optional[str]:
        try:
            self.page.get(f"https://x.com/{target_handle}")
            random_sleep(3, 5)
            first_tweet = self.page.ele(
                'xpath://article[@data-testid="tweet"]//a[contains(@href,"/status/")]',
                timeout=5,
            )
            if not first_tweet:
                return None
            href = first_tweet.attr("href")
            if not href:
                return None
            return "https://x.com" + href if href.startswith("/") else href
        except Exception:
            return None

    def get_tweet_text(self, tweet_url: str) -> str:
        try:
            self.page.get(tweet_url)
            random_sleep(2, 3)
            text_ele = self.page.ele('xpath://div[@data-testid="tweetText"]', timeout=3)
            return text_ele.text if text_ele else ""
        except Exception:
            return ""
