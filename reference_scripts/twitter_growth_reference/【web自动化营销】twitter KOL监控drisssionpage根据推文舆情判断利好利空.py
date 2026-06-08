import os
# 获取当前文件的完整路径
current_file_path=os.path.abspath(__file__)
# 获取当前文件所在的目录
current_dir=os.path.dirname(current_file_path)
print("current_dir",current_dir)
os.chdir(f"{current_dir}")

import time
import pandas as pd
from DrissionPage import ChromiumPage
from textblob import TextBlob
# pip install textblob -i https://pypi.tuna.tsinghua.edu.cn/simple
# pip install textblob


def twitter_sentiment_analysis():

    OUTPUT_PATH = r"KOL.csv"
    KOLS = ["realDonaldTrump", "elonmusk", "WhiteHouse"]
    SCROLL_TIMES = 5

    # ====================== 初始化浏览器 ======================
    page = ChromiumPage()

    def scroll_page():
        for _ in range(SCROLL_TIMES):
            page.run_js('window.scrollTo(0, document.body.scrollHeight);')
            time.sleep(2)

    # ====================== 数据采集 ======================
    def collect_data(kol):
        url = f"https://x.com/{kol}"
        page.get(url)
        time.sleep(3)

        scroll_page()

        tweets = page.eles('xpath://article//div[@data-testid="tweetText"]')
        print(f"共发现 {len(tweets)} 条推文")

        data_list = []

        for tweet in tweets:
            try:
                tweet_text = tweet.text
                print(f"推文内容: {tweet_text}")

                blob = TextBlob(tweet_text)
                sentiment = "利好" if blob.sentiment.polarity > 0 else "利空"

                affected_industries = (
                    "科技" if "tech" in tweet_text.lower()
                    else "金融" if "stock" in tweet_text.lower()
                    else "其他"
                )

                data_list.append({
                    'KOL': kol,
                    '推文内容': tweet_text,
                    '情感': sentiment,
                    '涉及行业': affected_industries
                })

            except Exception as e:
                print(f"处理推文失败: {str(e)}")
                continue

        return data_list

    # ====================== 主流程 ======================
    all_data = []

    for kol in KOLS:
        print(f"正在处理 KOL: {kol}")
        data = collect_data(kol)
        all_data.extend(data)
        time.sleep(2)

    if all_data:
        df = pd.DataFrame(all_data)
        df.to_csv(OUTPUT_PATH, index=False)
        print(f"成功保存数据到: {OUTPUT_PATH}")
    else:
        print("未采集到有效数据")

    page.quit()


if __name__ == "__main__":
    twitter_sentiment_analysis()
