import random
from dataclasses import dataclass, field
from datetime import datetime, timedelta


@dataclass
class AccountState:
    account_id: str
    daily_quota: int
    sent_today: int = 0
    next_available_at: datetime = field(default_factory=datetime.utcnow)

    def available(self, now=None) -> bool:
        now = now or datetime.utcnow()
        return self.sent_today < self.daily_quota and now >= self.next_available_at


def choose_account(accounts: list[AccountState], now=None) -> AccountState | None:
    available = [a for a in accounts if a.available(now)]
    return min(available, key=lambda x: x.sent_today) if available else None


def register_send(account: AccountState, min_wait=90, max_wait=420) -> None:
    account.sent_today += 1
    wait = random.randint(min_wait, max_wait)
    account.next_available_at = datetime.utcnow() + timedelta(seconds=wait)
