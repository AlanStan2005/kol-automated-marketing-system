import os
# 获取当前文件的完整路径
current_file_path=os.path.abspath(__file__)
# 获取当前文件所在的目录
current_dir=os.path.dirname(current_file_path)
print("current_dir",current_dir)
os.chdir(f"{current_dir}")

"""
Twitter群控脚本 - 基于cookie实现推特自动登录和发文
"""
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
thiscookie=json.loads(cookie1)

import os
import time
import random
from DrissionPage import ChromiumPage, ChromiumOptions

current_dir = os.path.dirname(os.path.abspath(__file__))


def random_sleep(min_s=2, max_s=4):
    time.sleep(random.uniform(min_s, max_s))


# ================= 功能一：针对特定推文转评赞 =================
def interact_with_tweet(page, tweet_id, reply_text):
    print(f"\n正在前往推文 {tweet_id} 的页面...")
    page.get(f"{tweet_id}")
    time.sleep(4)  # 等待推文加载完毕

    try:
        # 1. 点赞 (Like)
        like_btn = page.ele('xpath://button[@data-testid="like"]', timeout=2)
        if like_btn:
            like_btn.click()
            print("点赞成功！")
        else:
            print("未找到点赞按钮（可能已经点过了）")
        random_sleep()

        # 2. 转发 (Retweet)
        rt_btn = page.ele('xpath://button[@data-testid="retweet"]', timeout=2)
        if rt_btn:
            rt_btn.click()
            time.sleep(1)
            # 点击弹出的“Repost”确认按钮
            confirm_rt = page.ele('xpath://div[@data-testid="retweetConfirm"]', timeout=2)
            if confirm_rt:
                confirm_rt.click()
                print("转发成功！")
        else:
            print("未找到转发按钮（可能已经转发过了）")
        random_sleep()

        # 3. 评论 (Reply)
        reply_box = page.ele('xpath://div[@data-testid="tweetTextarea_0"]', timeout=2)
        if reply_box:
            reply_box.click()
            time.sleep(1)
            reply_box.input(reply_text)  # 输入文字
            time.sleep(1)
            # 点击发送回复按钮
            submit_btn = page.ele('xpath://button[@data-testid="tweetButtonInline"]', timeout=2)
            if submit_btn:
                submit_btn.click()
                print(f"评论成功：{reply_text}")
        random_sleep()

    except Exception as e:
        print(f"操作出现异常: {e}")


# ================= 功能二：监控用户最新推文 =================
def monitor_latest_tweet(page, target_handle, reply_text):
    print(f"\n正在前往 @{target_handle} 的主页...")
    page.get(f"https://x.com/{target_handle}")
    time.sleep(4)

    try:
        # 获取主页时间线上的第一条推文
        # 这里抓取页面上的第一个推文时间链接
        first_tweet = page.ele('xpath://article[@data-testid="tweet"]//a[contains(@href, "/status/")]', timeout=5)

        if first_tweet:
            tweet_url = first_tweet.attr('href')
            print(f"抓取到最新推文 ID: {tweet_url}")
            # 直接调用上面的函数处理这条推文
            interact_with_tweet(page, tweet_url, reply_text)
        else:
            print("没能在该用户主页找到任何推文。")
    except Exception as e:
        print(f"监控抓取异常: {e}")


# ================= 主程序 =================
if __name__ == "__main__":
    #启动浏览器
    
    #启动浏览器
    co=ChromiumOptions()
    co.set_user_data_path("")
    co.set_argument("--remote-debugging-port=0")  # 强制启动新端口
    co.set_argument("--no-first-run")
    co.set_argument("--no-default-browser-check")
    co.set_argument("--disable-blink-features=AutomationControlled")
    # 关键：禁止复用已有浏览器【默认复用】
    co.auto_port(True) # 自动分配端口，避免冲突
    driver=ChromiumPage(addr_or_opts=co)
    driver.set.cookies(thiscookie)

    print("\n--- 准备执行任务 ---")

    #针对特定帖子执行转评赞
    test_tweet_id = "https://x.com/elonmusk/status/2037333189895815247"
    reply_content = "This is a great update! Looking forward to it."
    interact_with_tweet(driver, test_tweet_id, reply_content)

    # # 监控某个用户最新推文并操作
    # target_user = "elonmusk"
    # auto_reply = "Absolutely agree! Drone tech is the future."
    # monitor_latest_tweet(driver, target_user, auto_reply)

    print("\n所有任务执行完毕！你可以在弹出的浏览器中核实结果。")
    input("按 Enter 键关闭浏览器...")
    driver.quit()