import os
import re
import time
import random
import urllib.parse
from datetime import datetime

import pandas as pd
from DrissionPage import ChromiumPage

KEYWORDS = [
    "drone",
    "UAV",
    "FPV drone",
    "drone motor",
    "drone parts",
    "drone procurement",
    "drone supplier",
    "drone manufacturer",
]

MAX_SCROLL = 8
TWEET_LIMIT_PER_KEYWORD = 120

SLEEP_MIN = 1.0
SLEEP_MAX = 1.8

RAW_TWEETS_OUT = "x_top_raw_tweets.csv"
KOL_OUT = "x_kol_from_top_dedup.csv"
QUEUE_OUT = "x_outreach_queue.csv"


def human_sleep(a=SLEEP_MIN, b=SLEEP_MAX):
    time.sleep(a + random.random() * (b - a))


def ensure_logged_in(page: ChromiumPage):
    page.get("https://x.com/home")
    time.sleep(1.5)
    print("\n✅ 浏览器已打开 X。请确认：已登录 & 没有验证弹窗。")
    print("如果没登录/有验证，请在浏览器里完成后回到终端按 Enter 继续...")
    input()


def build_top_search_url(keyword: str) -> str:
    q = urllib.parse.quote(keyword)
    return f"https://x.com/search?q={q}&src=typed_query"


def safe_text(ele) -> str:
    try:
        return (ele.text or "").strip()
    except Exception:
        return ""


def extract_username_from_article(article):
    txt = safe_text(article)
    m = re.search(r"@([A-Za-z0-9_]{1,15})", txt)
    if m:
        return "@" + m.group(1)
    return ""


def extract_display_name_from_article(article):
    txt = safe_text(article)
    lines = [x.strip() for x in txt.splitlines() if x.strip()]
    for i, ln in enumerate(lines):
        if ln.startswith("@") and i > 0:
            return lines[i - 1]
    return lines[0] if lines else ""


def extract_tweet_text(article):
    t = article.ele('xpath:.//div[@data-testid="tweetText"]', timeout=0.3)
    return safe_text(t) if t else ""


def extract_tweet_link(article):
    a = article.ele('xpath:.//a[contains(@href,"/status/")]', timeout=0.3)
    if not a:
        return ""
    href = a.attr("href") or ""
    if href.startswith("http"):
        return href
    if href.startswith("/"):
        return "https://x.com" + href
    return ""


def collect_top_for_keyword(page: ChromiumPage, keyword: str):
    url = build_top_search_url(keyword)
    page.get(url)
    time.sleep(2.5)

    rows = []
    seen_links = set()

    for i in range(MAX_SCROLL):
        articles = page.eles('xpath://article[@data-testid="tweet"]', timeout=5)
        print(f"[{keyword}] scroll {i+1}/{MAX_SCROLL}  tweets_on_page={len(articles)}")

        for art in articles:
            try:
                link = extract_tweet_link(art)
                if not link or link in seen_links:
                    continue
                seen_links.add(link)

                username = extract_username_from_article(art)
                display_name = extract_display_name_from_article(art)
                text = extract_tweet_text(art)
                if not username:
                    continue

                rows.append({
                    "keyword": keyword,
                    "username": username,
                    "display_name": display_name,
                    "tweet_link": link,
                    "tweet_text": text[:500],
                    "collected_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                })

                if len(rows) >= TWEET_LIMIT_PER_KEYWORD:
                    break
            except Exception:
                continue

        if len(rows) >= TWEET_LIMIT_PER_KEYWORD:
            break
        try:
            page.scroll.down(2800)
        except Exception:
            pass
        human_sleep()

    return rows


def make_kol_table(df_tweets: pd.DataFrame) -> pd.DataFrame:
    cnt = (df_tweets.groupby("username")
           .size()
           .reset_index(name="hit_tweet_count"))

    # 汇总关键词
    hit_kw = (df_tweets.groupby("username")["keyword"]
              .apply(lambda s: ",".join(sorted(set(s))))
              .reset_index(name="keywords_hit"))

    name = (df_tweets.sort_values("collected_at")
            .groupby("username")["display_name"]
            .last()
            .reset_index())

    out = cnt.merge(hit_kw, on="username", how="left").merge(name, on="username", how="left")
    out["profile_url"] = out["username"].apply(lambda u: f"https://x.com/{u[1:]}" if u.startswith("@") else "")
    return out.sort_values("hit_tweet_count", ascending=False)


def make_outreach_queue(df_kol: pd.DataFrame) -> pd.DataFrame:
    def priority(n):
        if n >= 5:
            return "High"
        if n >= 2:
            return "Medium"
        return "Low"

    q = df_kol.copy()
    q["priority"] = q["hit_tweet_count"].apply(priority)
    q["dm_draft_hint"] = (
        "Manual only. Suggest engage publicly first. "
        "DM draft: who you are + what you offer + ask permission + opt-out."
    )
    cols = ["priority", "username", "display_name", "profile_url", "hit_tweet_count", "keywords_hit", "dm_draft_hint"]
    return q[cols].sort_values(["priority", "hit_tweet_count"], ascending=[True, False])


def main():
    print("=== X TOP 搜索采集开始 ===")
    print("当前目录：", os.getcwd())
    print("关键词数量：", len(KEYWORDS))

    page = ChromiumPage()
    ensure_logged_in(page)

    all_tweets = []
    for kw in KEYWORDS:
        rows = collect_top_for_keyword(page, kw)
        all_tweets.extend(rows)

        if all_tweets:
            pd.DataFrame(all_tweets).to_csv(RAW_TWEETS_OUT, index=False, encoding="utf-8-sig")
            print(f"✅ 已更新 {RAW_TWEETS_OUT}（累计 {len(all_tweets)} 条推文）")

    if not all_tweets:
        print("❌ 没抓到推文。请检查：是否登录/是否被验证/页面是否正常加载推文。")
        return

    df_tweets = pd.DataFrame(all_tweets)
    df_tweets.to_csv(RAW_TWEETS_OUT, index=False, encoding="utf-8-sig")

    df_kol = make_kol_table(df_tweets)
    df_kol.to_csv(KOL_OUT, index=False, encoding="utf-8-sig")

    queue = make_outreach_queue(df_kol)
    queue.to_csv(QUEUE_OUT, index=False, encoding="utf-8-sig")

    print(f"\n✅ DONE: {RAW_TWEETS_OUT} 推文条数={len(df_tweets)}")
    print(f"✅ DONE: {KOL_OUT} KOL数={len(df_kol)}")
    print(f"✅ DONE: {QUEUE_OUT} 触达队列已生成")
    print("=== 完成 ===")


if __name__ == "__main__":
    main()