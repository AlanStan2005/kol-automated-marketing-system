import requests
import csv
import time

import json
cookie1=r'''
[
  {
    "name": "auth_token",
    "value": "YOUR_AUTH_TOKEN"
  },
  {
    "name": "ct0",
    "value": "YOUR_CT0"
  }
]
'''
thiscookie1=json.loads(cookie1)

# 这里填你自己的 Bearer Token
BEARER_TOKEN = thiscookie1#不是cookie

headers = {
    "Authorization": f"Bearer {BEARER_TOKEN}"
}


def get_tweets(keyword, max_results=10):
    url = "https://api.x.com/2/tweets/search/recent"
    params = {
        "query": keyword,
        "max_results": max_results,
        # "tweet.fields": "created_at,author_id,lang"
    }

    response = requests.get(url, headers=headers, params=params, timeout=20)
    response.raise_for_status()
    data = response.json()
    return data.get("data", [])


def save_to_csv(rows, file_name="tweets_result.csv"):
    with open(file_name, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["tweet_id", "author_id", "created_at", "text", "lang"])

        for item in rows:
            writer.writerow([
                item.get("id", ""),
                item.get("author_id", ""),
                item.get("created_at", ""),
                item.get("text", "").replace("\n", " "),
                item.get("lang", "")
            ])


if __name__ == "__main__":
    keyword = "shipping lang:en -is:retweet"
    print("开始采集...")

    try:
        tweets = get_tweets(keyword, max_results=10)
        print("采集到条数:", len(tweets))
        save_to_csv(tweets, "tweets_result.csv")
        print("已经保存到 tweets_result.csv")
    except Exception as e:
        print("运行出错了:", e)

    time.sleep(1)
