import os
# 获取当前文件的完整路径
current_file_path=os.path.abspath(__file__)
# 获取当前文件所在的目录
current_dir=os.path.dirname(current_file_path)
print("current_dir",current_dir)
os.chdir(f"{current_dir}")

# ===================== 你的Cookie（直接粘贴即可） =====================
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
# 解析Cookie
import json
import time
import random
thiscookie1 = json.loads(cookie1)

from twitter.account import Account
#pip install twitter-api-client#【需要用到美国的IP地址】用github的IP进行发文试了下可以【并不现在python版本】


url="https://x.com/be_myself66/status/1849882706118901946"
tweet_id = int("2036612020750225663")# 只填数字ID！！！
comment=r"大家好"

cookies_dict = {}
for item in thiscookie1:
    if item["name"]!="__cf_bm":
        cookies_dict[item["name"]] = item["value"]
account = Account(cookies=cookies_dict)
# ===================== 核心：登录账号 =====================
# account = Account(cookies={
#     "ct0": next((item["value"] for item in thiscookie1 if item.get("name") == "ct0"), None),
#     "auth_token": next((item["value"] for item in thiscookie1 if item.get("name") == "auth_token"), None)
#     })
print("✅ 账号登录成功！")

#【点赞】正常进行
time.sleep(random.uniform(1,2))
try:
    account.like(tweet_id=tweet_id)
    print(f"✅ 点赞成功 | 推文ID: {tweet_id}")
except Exception as e:
    print(f"❌ 点赞失败：{str(e)}")

#【评论】偶尔有效
time.sleep(random.uniform(10,15))
try:# 
    account.reply(text=comment, tweet_id=tweet_id)
    print(f"✅ 评论成功: {tweet_id}")
except Exception as e:
    print(f"❌ 评论失败：{e}")
# 【转发】
time.sleep(random.uniform(10,15))
# 原生转发【有效】
time.sleep(1)
try:
    account.retweet(tweet_id=tweet_id)
    print(f"✅ 转发成功：{tweet_id}")
except Exception as e:
    print(f"❌ 转发失败：{e}")
# time.sleep(random.uniform(13,5))
# # 引用转发
# try:
#     account.quote(text=comment, tweet_id=tweet_id)
#     print(f"✅ 引用转发成功：{tweet_id}")
# except Exception as e:
#     print(f"❌ 引用转发失败：{e}")