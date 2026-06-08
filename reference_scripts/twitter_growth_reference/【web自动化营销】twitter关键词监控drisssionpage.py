import time
from DrissionPage import ChromiumPage
from transformers import pipeline
# pip install transformers
# pip install "transformers[torch]" -i https://pypi.tuna.tsinghua.edu.cn/simple
import pandas as pd
from datetime import datetime

TWITTER_USERS=[
    'realDonaldTrump',
    'ZelenskyyUa',
    'khamenei_ir',
    'KremlinRussia_E',
    'leehsienloong',
    'JustinTrudeau',
]

KEYWORDS=['war','attack','bomb','resign','emergency','dead','killed','strike','nuclear','爆炸','袭击']
TWEETS_PER_USER=10

print("Loading RoBERTa sentiment model...")
sentiment_model=pipeline(
    "sentiment-analysis",
    model="cardiffnlp/twitter-roberta-base-sentiment"
)

def scroll_page(page, times=10):
    for _ in range(times):
        page.run_js('window.scrollTo(0, document.body.scrollHeight);')
        time.sleep(1.5)

page=ChromiumPage()
results=[]

for username in TWITTER_USERS:
    print(f"\n===== 正在抓取 @{username} 的推文 =====")
    url=f"https://x.com/{username}"
    page.get(url)
    time.sleep(5)
    scroll_page(page)
    articles=page.eles('xpath://article')
    print(f"共找到 {len(articles)} 条推文，分析前 {TWEETS_PER_USER} 条：")
    for article in articles[:TWEETS_PER_USER]:
        try:
            content=article.ele('xpath:.//div[@lang]').text
            time_ele=article.ele('xpath:.//time')
            timestamp=time_ele.attr('datetime') if time_ele else "未知"
            sentiment=sentiment_model(content)[0]
            label=sentiment['label']
            score=round(sentiment['score'], 3)
            is_black_swan = (
                label == 'LABEL_0' and
                any(k in content.lower() for k in KEYWORDS)
            )
            print(f"\n📝 {timestamp} @{username}")
            print(content)
            print(f"情绪：{label} | 置信度：{score} | 黑天鹅：{'是' if is_black_swan else '否'}")
            results.append({
                '账号': username,
                '时间': timestamp,
                '推文': content,
                '情绪': label,
                '置信度': score,
                '是否黑天鹅': '是' if is_black_swan else '否'
            })
        except Exception as e:
            print(f"跳过推文，出错：{e}")
            continue
page.quit()

df=pd.DataFrame(results)
fname=f"推文监控_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
df.to_excel(fname, index=False)
print(f"\n✅ 结果已导出为：{fname}")

