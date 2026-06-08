"""AI generated DM and comment copy."""

from __future__ import annotations

import random
from typing import Optional

from . import config


class AIContentGenerator:
    def __init__(self, api_key: str = config.OPENAI_API_KEY, model: str = config.OPENAI_MODEL):
        self.api_key = api_key.strip()
        self.model = model
        self.client = None
        self.legacy_openai = None

        if not self.api_key:
            return

        try:
            from openai import OpenAI

            self.client = OpenAI(api_key=self.api_key)
        except Exception:
            try:
                import openai

                openai.api_key = self.api_key
                self.legacy_openai = openai
            except Exception:
                self.client = None
                self.legacy_openai = None

    def _chat(self, prompt: str, temperature: float, max_tokens: int) -> Optional[str]:
        if not self.client and not self.legacy_openai:
            return None
        try:
            if self.client:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                return response.choices[0].message.content.strip()

            response = self.legacy_openai.ChatCompletion.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return response.choices[0].message.content.strip()
        except Exception as exc:
            print(f"AI generation failed: {exc}")
            return None

    def generate_dm(self, target_handle: str, bio: str, latest_tweet: str = "") -> str:
        prompt = f"""
You are a professional market representative for a drone parts supplier.
Write one friendly X direct message to @{target_handle}.

Profile bio:
{bio}

Latest post:
{latest_tweet or "None"}

Requirements:
- Sound natural and sincere, not like bulk advertising.
- Mention a concrete interest from the profile or post when possible.
- Introduce us as a China-based high quality drone motor and parts manufacturer.
- Mention OEM/ODM support.
- Politely ask whether a further conversation by WhatsApp or email is welcome.
- Keep it within 120 to 200 characters.
- Output only the final DM body.
"""
        message = self._chat(prompt, temperature=0.85, max_tokens=250)
        return (message or self._fallback_dm(target_handle)).strip().strip('"')

    def generate_comment(self, tweet_text: str) -> str:
        prompt = f"""
Write a natural, positive, specific English comment for this X post.
Keep it within 50 to 120 characters.

Post:
{tweet_text}

Output only the comment.
"""
        comment = self._chat(prompt, temperature=0.7, max_tokens=150)
        return comment or "Interesting take. Thanks for sharing this."

    def _fallback_dm(self, handle: str) -> str:
        templates = [
            (
                f"Hi @{handle}, we make drone motors and parts in China with OEM/ODM support. "
                "Would you be open to a quick chat by email or WhatsApp?"
            ),
            (
                f"Hey @{handle}, I liked your drone-related content. We supply quality UAV "
                "motors and parts. Open to exploring a small collaboration?"
            ),
            (
                f"Hello @{handle}, we are a drone parts manufacturer in China. If OEM/ODM "
                "hardware supply is relevant, could we connect?"
            ),
        ]
        return random.choice(templates)
