"""Project configuration.

Fill API keys, cookies, and target data before running a real batch.
"""

from __future__ import annotations

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
LOG_DIR = BASE_DIR / "logs"

ACCOUNTS_FILE = DATA_DIR / "accounts.json"
TARGET_CSV = DATA_DIR / "drone_twitter_kol.csv"
DM_LOG_FILE = LOG_DIR / "dm_sent_log.csv"
INTERACT_LOG_FILE = LOG_DIR / "interact_log.csv"

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = "gpt-4o-mini"

DAILY_DM_LIMIT_NORMAL = 30
DAILY_LIKE_LIMIT_NORMAL = 80
DAILY_COMMENT_LIMIT_NORMAL = 40
DAILY_FOLLOW_LIMIT_NORMAL = 20

DM_DELAY_RANGE = (45, 90)
LIKE_DELAY_RANGE = (8, 18)
COMMENT_DELAY_RANGE = (15, 30)
FOLLOW_DELAY_RANGE = (20, 45)

PROB_LIKE_AFTER_DM = 0.4
PROB_FOLLOW_AFTER_DM = 0.2
PROB_COMMENT_AFTER_DM = 0.1

BATCH_SIZE = 5
BATCH_REST_MINUTES = 10
BATCH_REST_MAX_MINUTES = 30

CHROME_DATA_DIR = BASE_DIR / "x_profiles"
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
]
VIEWPORT_SIZES = [(1920, 1080), (1366, 768), (1536, 864)]
