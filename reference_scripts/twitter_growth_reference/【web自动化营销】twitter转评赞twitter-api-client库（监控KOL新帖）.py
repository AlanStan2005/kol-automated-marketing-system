import os
import sys
import json
import time
from typing import Optional, Dict, Any
from twitter.account import Account
from twitter.constants import Operation
current_file_path = os.path.abspath(__file__)
current_dir = os.path.dirname(current_file_path)
print("current_dir =", current_dir)
os.chdir(current_dir)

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

thiscookie1 = json.loads(cookie1)

# ===== 依赖库 =====
# pip install twitter-api-client


def get_cookie_value(cookie_list, name: str) -> Optional[str]:
    """从 cookie 列表中获取指定 cookie 值。"""
    for item in cookie_list:
        if item.get("name") == name:
            return item.get("value")
    return None


def build_account() -> Account:
    """
    使用 cookie 建立 Account 对象。
    """
    ct0 = get_cookie_value(thiscookie1, "ct0")
    auth_token = get_cookie_value(thiscookie1, "auth_token")

    if not ct0 or not auth_token:
        raise ValueError("缺少 ct0 或 auth_token，请检查 cookie。")

    account = Account(cookies={
        "ct0": ct0,
        "auth_token": auth_token,
    })
    return account


class TwitterRequestsMVP:
    """
    Twitter 请求最小可行版本：
    1. 初始化账户
    2. 获取用户最新贴文
    3. 对贴文进行点赞/转发/评论
    4. 监控用户，发现新贴文后触发互动流程
    """

    def __init__(self):
        self.account = build_account()
        self.state_file = os.path.join(current_dir, "state.json")
        self.state = self.load_state()
        self.last_seen_post_id = None

    def load_state(self) -> Dict[str, str]:
        """从 state.json 加载每个用户的 last_seen_post_id。"""
        if os.path.exists(self.state_file):
            try:
                with open(self.state_file, "r", encoding="utf-8") as f:
                    state = json.load(f)
                if isinstance(state, dict):
                    return {str(k): str(v) for k, v in state.items()}
            except Exception as e:
                print(f"[WARN] 无法解析 state.json，已重置状态: {e}")
        return {}

    def save_state(self) -> None:
        """将当前监控 state 持久化到 state.json。"""
        try:
            with open(self.state_file, "w", encoding="utf-8") as f:
                json.dump(self.state, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[ERROR] 保存 state.json 失败: {e}")

    def get_latest_post(self, username: str) -> Dict[str, Any]:
        """
        获取用户最新贴文。
        """
        print(f"[INFO] 正在获取 @{username} 的最新贴文...")
        try:
            user_operation = (Operation.UserByScreenName[1], Operation.UserByScreenName[2])
            user_response = self.account.gql('GET', user_operation, {
                'screen_name': username
            })
            user_result = user_response.get('data', {}).get('user', {}).get('result', {})
            user_id = int(user_result.get('rest_id'))
            if not user_id:
                raise ValueError('无法解析用户 ID')

            tweets_operation = (Operation.UserTweets[1], Operation.UserTweets[2])
            tweets_response = self.account.gql('GET', tweets_operation, {
                'userId': user_id
            })
            timeline = tweets_response.get('data', {})
            timeline = timeline.get('user', {}).get('result', {}).get('timeline_v2', {}).get('timeline', {})
            instructions = timeline.get('instructions', [])

            for instruction in instructions:
                for entry in instruction.get('entries', []):
                    content = entry.get('content', {})
                    if content.get('__typename') != 'TimelineTimelineItem':
                        continue
                    tweet_result = content.get('itemContent', {}).get('tweet_results', {}).get('result', {})
                    tweet_id = tweet_result.get('rest_id')
                    tweet_text = tweet_result.get('legacy', {}).get('full_text') or tweet_result.get('legacy', {}).get('text')
                    if tweet_id and tweet_text:
                        return {
                            'id': str(tweet_id),
                            'text': tweet_text
                        }

            print(f"[INFO] @{username} 没有找到贴文")
            return None
        except Exception as e:
            print(f"[ERROR] 获取 @{username} 最新贴文失败: {e}")
            return None

    def like_post(self, post_id: str) -> bool:
        """
        点赞贴文。
        """
        try:
            print(f"[LIKE] 准备点赞贴文: {post_id}")
            self.account.like(int(post_id))
            print(f"[LIKE] 点赞成功: {post_id}")
            return True
        except Exception as e:
            print(f"[LIKE] 点赞失败: {e}")
            return False

    def repost_post(self, post_id: str) -> bool:
        """
        转发贴文。
        失败不影响主流程。
        """
        try:
            print(f"[REPOST] 准备转发贴文: {post_id}")
            result = self.account.retweet(int(post_id))
            print(f"[REPOST] 转发成功: {post_id}")
            if result:
                print(f"[REPOST] 原始响应: {result}")
            return True
        except Exception as e:
            error_msg = str(e)
            if "Expecting value" in error_msg:
                print(f"[REPOST] 转发异常：接口返回空内容/非 JSON/已转发或风控: {error_msg}")
            else:
                print(f"[REPOST] 转发失败: {error_msg}")
            return False

    def reply_post(self, post_id: str, text: str) -> bool:
        """
        评论贴文。
        """
        try:
            print(f"[REPLY] 准备评论贴文: {post_id}")
            print(f"[REPLY] 评论内容: {text}")
            self.account.reply(int(post_id), text)
            print(f"[REPLY] 评论成功: {post_id}")
            return True
        except Exception as e:
            print(f"[REPLY] 评论失败: {e}")
            return False

    def process_post(self, post: Dict[str, Any], reply_text: str = "Nice post!") -> None:
        """对指定贴文执行互动流程。"""
        post_id = post["id"]
        print("\n[PROCESS] 开始处理新贴文")
        print(f"[PROCESS] post_id = {post_id}")
        print(f"[PROCESS] text = {post['text']}")

        like_ok = self.like_post(post_id)
        repost_ok = self.repost_post(post_id)
        reply_ok = self.reply_post(post_id, reply_text)

        print(f"[RESULT] like={like_ok}, repost={repost_ok}, reply={reply_ok}")

    def monitor_user(self, username: str, interval_seconds: int = 60, rounds: Optional[int] = None) -> None:
        """
        监控用户最新贴文并触发互动。
        如果 rounds=None，则一直循环；否则只循环指定轮次。
        """
        self.last_seen_post_id = self.state.get(username)
        print(f"\n[MONITOR] 开始监控 @{username}")
        print(f"[MONITOR] 每 {interval_seconds} 秒检查一次，rounds={rounds if rounds is not None else '无限'}")

        round_index = 0
        while rounds is None or round_index < rounds:
            round_index += 1
            print(f"\n[MONITOR] 第 {round_index}/{rounds if rounds is not None else '∞'} 轮")
            post = self.get_latest_post(username)
            if post is None:
                print("[MONITOR] 未获取到贴文，跳过")
            else:
                current_post_id = post["id"]

                if current_post_id != self.last_seen_post_id:
                    if self.last_seen_post_id is None:
                        print(f"[MONITOR] 首次发现最新贴文: {current_post_id}，立即执行转评赞")
                    else:
                        print(f"[MONITOR] 发现新贴文！旧={self.last_seen_post_id} 新={current_post_id}")
                    
                    self.process_post(post)
                    self.last_seen_post_id = current_post_id
                    self.state[username] = current_post_id
                    self.save_state()
                else:
                    print("[MONITOR] 暂无新贴文")

            if rounds is not None and round_index >= rounds:
                break

            try:
                time.sleep(interval_seconds)
            except KeyboardInterrupt:
                print("[MONITOR] 监控已手动终止")
                break


if __name__ == "__main__":
    bot = TwitterRequestsMVP()
    target_user = "elonmusk"
    interval = 60
    rounds = None
    test_mode = "--test" in sys.argv

    if test_mode:
        print("\n========== 测试模式：获取并处理最新贴文 ==========")
        latest_post = bot.get_latest_post(target_user)
        if latest_post:
            bot.process_post(latest_post, reply_text="This is a demo reply.")
        else:
            print("[ERROR] 未能获取示例用户的最新贴文，测试模式结束。")
    else:
        print("\n========== 监控用户最新内容 ==========")
        bot.monitor_user(target_user, interval_seconds=interval, rounds=rounds)
