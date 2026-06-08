
import os
import json
import time
import random
from datetime import datetime
from typing import Optional, Dict, Any, List
import requests
import openai#pip install openai
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

# ===================== 核心配置区 =====================
# 1. X平台认证配置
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
# Bearer Token：用于网页端接口请求，若请求失败请以实际抓包结果为准
X_BEARER_TOKEN = os.getenv("X_BEARER_TOKEN", "")

# 2. OpenAI API配置（用于生成智能评论）
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "") 
OPENAI_BASE_URL = "https://api.openai.com/v1" 
OPENAI_MODEL = "gpt-4o"  

# 3. X平台GraphQL接口ID（从浏览器抓包更新，若接口报错则需刷新）
GRAPHQL_ID = {
    "user_by_screen_name": "G3KGOASz96M-Qu0nwmGXNg",
    "user_tweets": "H8OOoI-5ZE4NxgRr8lfyWg",
    "favorite_tweet": "lI07N61twFgted2EgXILM7A",
    "create_retweet": "ojPdsZsimiJrUGLR1sjUtA",
    "create_tweet": "SoVnbfCwb7tXhXZ_qhFmfw"
}

# 4. 浏览器UA
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"

# 5. 其他配置
REQUEST_TIMEOUT = 30
MAX_RETRY_TIMES = 3  # 网络请求最大重试次数
# ==============================================================================

# 初始化OpenAI客户端
openai_client = None
try:
    if OPENAI_API_KEY and "your_" not in OPENAI_API_KEY:
        openai_client = openai.OpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_BASE_URL)
except Exception as e:
    print(f"OpenAI客户端初始化异常: {e}")


class TwitterBot:
    """Twitter(X)群控脚本 - 支持AI智能评论与稳定用户监控"""

    def __init__(self, accounts: Dict[Any, Dict[str, str]], state_file: str = "twitter_state.json"):
        self.accounts = accounts
        self.state_file = state_file
        self.processed_tweet_ids = set()
        self.load_state()
        self.session = requests.Session()

    def _build_headers(self, account: Dict[str, str]) -> Dict[str, str]:
        """构建完整请求头，包含Authorization Bearer Token"""
        return {
            "authority": "x.com",
            "accept": "*/*",
            "accept-language": "zh-CN,zh;q=0.9,en;q=0.8",
            "authorization": f"Bearer {X_BEARER_TOKEN}",
            "content-type": "application/json",
            "origin": "https://x.com",
            "referer": "https://x.com/",
            "sec-ch-ua": '"Chromium";v="122", "Not(A:Brand";v="24", "Google Chrome";v="122"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"Windows"',
            "sec-fetch-dest": "empty",
            "sec-fetch-mode": "cors",
            "sec-fetch-site": "same-origin",
            "user-agent": USER_AGENT,
            "x-csrf-token": account["ct0"],
            "x-twitter-active-user": "yes",
            "x-twitter-auth-type": "OAuth2Session",
            "x-twitter-client-language": "zh-cn",
            "cookie": f'auth_token={account["auth_token"]}; ct0={account["ct0"]}'
        }

    @retry(
        stop=stop_after_attempt(MAX_RETRY_TIMES),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((requests.exceptions.RequestException,))
    )
    def _request(self, method: str, url: str, account: Dict[str, str], **kwargs) -> requests.Response:
        headers = self._build_headers(account)
        kwargs.setdefault("timeout", REQUEST_TIMEOUT)
        kwargs.setdefault("headers", headers)

        response = self.session.request(method, url, **kwargs)
        
        # 处理429限流
        if response.status_code == 429:
            reset_time = int(response.headers.get("x-rate-limit-reset", time.time() + 60))
            wait_time = max(reset_time - time.time(), 5)
            print(f"⚠️ 触发限流，等待 {wait_time:.1f} 秒...")
            time.sleep(wait_time)
            raise requests.exceptions.RequestException("Rate limited, retrying...")
        
        response.raise_for_status()
        return response

    def _get_user_id(self, account: Dict[str, str], username: str) -> Optional[str]:
        """通过用户名获取用户rest_id"""
        try:
            url = f"https://x.com/i/api/graphql/{GRAPHQL_ID['user_by_screen_name']}/UserByScreenName"
            params = {
                "variables": json.dumps({"screen_name": username, "withSafetyModeUserFields": True}),
                "features": json.dumps({
                    "hidden_profile_likes_enabled": True,
                    "subscriptions_verification_info_verified_since_enabled": True,
                    "creator_subscriptions_tweet_preview_api_enabled": True,
                    "responsive_web_graphql_timeline_navigation_enabled": True
                })
            }
            response = self._request("GET", url, account, params=params)
            data = response.json()
            return data["data"]["user"]["result"]["rest_id"]
        except Exception as e:
            print(f"获取用户ID失败: {e}")
            return None

    def load_state(self):
        """加载已处理推文状态"""
        if os.path.exists(self.state_file):
            try:
                with open(self.state_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.processed_tweet_ids = set(data.get("processed_tweet_ids", []))
                print(f"状态文件加载成功: {self.state_file}")
            except Exception as e:
                print(f"状态文件加载失败: {e}")
                self.processed_tweet_ids = set()

    def save_state(self):
        """保存已处理推文状态"""
        try:
            data = {
                "processed_tweet_ids": list(self.processed_tweet_ids),
                "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            with open(self.state_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"状态文件保存失败: {e}")

    def get_account_names(self) -> List[Any]:
        return list(self.accounts.keys())

    def _clean_comment(self, comment: str) -> str:
        if not comment:
            return ""
        
        # 1. 只取第一段
        comment = comment.strip().split("\n")[0]
        
        # 2. 去掉常见前缀
        prefixes = ["Comment:", "评论:", "Here's a comment:", "以下是评论："]
        for prefix in prefixes:
            if comment.lower().startswith(prefix.lower()):
                comment = comment[len(prefix):].strip()
        
        # 3. 去掉首尾引号
        comment = comment.strip("\"'")
        
        # 4. 限制长度（X平台评论建议不超过280字符）
        if len(comment) > 280:
            comment = comment[:277] + "..."
        
        return comment

    def generate_comment(self, tweet_text: str) -> str:
        prompt = f"""请为以下X(Twitter)帖子生成一条自然、友好、有针对性的英文评论，
要求：1. 不要太长，1-2句话；2. 看起来像真人写的，不要太官方；3. 可以适当表达观点或提问。
帖子内容：{tweet_text}"""

        try:
            if openai_client:
                response = openai_client.chat.completions.create(
                    model=OPENAI_MODEL,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.8,
                    max_tokens=100
                )
                raw_comment = response.choices[0].message.content.strip()
                cleaned_comment = self._clean_comment(raw_comment)
                return cleaned_comment or "Great post!"
            else:
                # 兜底逻辑
                return "Thanks for sharing! Interesting perspective."
        except Exception as e:
            print(f"AI评论生成异常: {e}，使用备用评论")
            return "Thanks for sharing! Interesting perspective."

    def like_tweet(self, account_name: Any, tweet_id: str) -> bool:
        """点赞推文"""
        if account_name not in self.accounts:
            print(f"账号 {account_name} 不存在")
            return False

        try:
            account = self.accounts[account_name]
            url = f"https://x.com/i/api/graphql/{GRAPHQL_ID['favorite_tweet']}/FavoriteTweet"
            payload = {"variables": {"tweet_id": tweet_id}, "queryId": GRAPHQL_ID['favorite_tweet']}
            response = self._request("POST", url, account, json=payload)
            res_data = response.json()
            if "errors" not in res_data:
                print(f"✅ 账号 {account_name} 点赞成功 -> {tweet_id}")
                return True
            else:
                print(f"❌ 点赞失败: {res_data['errors']}")
                return False
        except Exception as e:
            print(f"❌ 点赞异常: {e}")
            return False

    def retweet_tweet(self, account_name: Any, tweet_id: str) -> bool:
        """转发推文"""
        if account_name not in self.accounts:
            print(f"账号 {account_name} 不存在")
            return False

        try:
            account = self.accounts[account_name]
            url = f"https://x.com/i/api/graphql/{GRAPHQL_ID['create_retweet']}/CreateRetweet"
            payload = {"variables": {"tweet_id": tweet_id, "dark_request": False}, "queryId": GRAPHQL_ID['create_retweet']}
            response = self._request("POST", url, account, json=payload)
            res_data = response.json()
            if "errors" not in res_data:
                print(f"✅ 账号 {account_name} 转发成功 -> {tweet_id}")
                return True
            else:
                print(f"❌ 转发失败: {res_data['errors']}")
                return False
        except Exception as e:
            print(f"❌ 转发异常: {e}")
            return False

    def comment_tweet(self, account_name: Any, tweet_id: str, comment: str) -> bool:
        """评论推文（回复）"""
        if account_name not in self.accounts:
            print(f"账号 {account_name} 不存在")
            return False

        try:
            account = self.accounts[account_name]
            url = f"https://x.com/i/api/graphql/{GRAPHQL_ID['create_tweet']}/CreateTweet"
            payload = {
                "variables": {
                    "tweet_text": comment,
                    "reply": {"in_reply_to_tweet_id": tweet_id, "exclude_reply_user_ids": []},
                    "dark_request": False,
                    "media": {"media_entities": [], "possibly_sensitive": False},
                    "semantic_annotation_ids": [],
                    "withDownvotePerspective": False,
                    "withReactionsMetadata": False,
                    "withReactionsPerspective": False
                },
                "features": {
                    "tweetypie_unmention_optimization_enabled": True,
                    "view_counts_everywhere_api_enabled": True,
                    "longform_notetweets_consumption_enabled": True,
                    "freedom_of_speech_not_reach_fetch_enabled": True,
                    "standardized_nudges_misinfo": True,
                    "tweet_with_visibility_results_prefer_gql_limited_actions_policy_enabled": True,
                    "longform_notetweets_rich_text_read_enabled": True,
                    "longform_notetweets_inline_media_enabled": True,
                    "responsive_web_graphql_exclude_directive_enabled": True,
                    "verified_phone_label_enabled": False,
                    "creator_subscriptions_tweet_preview_api_enabled": True,
                    "responsive_web_graphql_timeline_navigation_enabled": True,
                    "responsive_web_graphql_skip_user_profile_image_extensions_enabled": False
                },
                "queryId": GRAPHQL_ID['create_tweet']
            }
            response = self._request("POST", url, account, json=payload)
            res_data = response.json()
            if "errors" not in res_data:
                print(f"✅ 账号 {account_name} 评论成功 -> {tweet_id}: {comment}")
                return True
            else:
                print(f"❌ 评论失败: {res_data['errors']}")
                return False
        except Exception as e:
            print(f"❌ 评论异常: {e}")
            return False

    def interact_tweet(self, account_name: Any, tweet_id: str, tweet_text: str,
                       do_like: bool = True, do_retweet: bool = True, do_comment: bool = True) -> Dict[str, Any]:
        """执行转评赞互动"""
        result = {
            "tweet_id": tweet_id,
            "liked": False,
            "retweeted": False,
            "commented": False,
            "comment_text": ""
        }

        comment_text = self.generate_comment(tweet_text)
        result["comment_text"] = comment_text

        print("\n===== 帖子互动任务 =====")
        print(f"tweet_id: {tweet_id}")
        print(f"tweet_text: {tweet_text}")
        print(f"AI生成评论: {comment_text}")

        if do_like:
            result["liked"] = self.like_tweet(account_name, tweet_id)
            time.sleep(random.uniform(1, 3))

        if do_retweet:
            result["retweeted"] = self.retweet_tweet(account_name, tweet_id)
            time.sleep(random.uniform(1, 3))

        if do_comment:
            result["commented"] = self.comment_tweet(account_name, tweet_id, comment_text)

        return result

    def get_latest_tweet_by_user(self, account_name: Any, username: str) -> Optional[Dict[str, Any]]:
        if account_name not in self.accounts:
            print(f"账号 {account_name} 不存在")
            return None
        
        account = self.accounts[account_name]
        user_id = self._get_user_id(account, username)
        if not user_id:
            return None

        try:
            url = f"https://x.com/i/api/graphql/{GRAPHQL_ID['user_tweets']}/UserTweets"
            params = {
                "variables": json.dumps({
                    "userId": user_id,
                    "count": 20,
                    "includePromotedContent": False,
                    "withQuickPromoteEligibilityTweetFields": False,
                    "withVoice": False,
                    "withV2Timeline": True
                }),
                "features": json.dumps({
                    "rweb_tipjar_consumption_enabled": True,
                    "responsive_web_graphql_exclude_directive_enabled": True,
                    "verified_phone_label_enabled": False,
                    "creator_subscriptions_tweet_preview_api_enabled": True,
                    "responsive_web_graphql_timeline_navigation_enabled": True,
                    "responsive_web_graphql_skip_user_profile_image_extensions_enabled": False,
                    "communities_web_enable": True,
                    "tweetypie_unmention_optimization_enabled": True,
                    "view_counts_everywhere_api_enabled": True,
                    "longform_notetweets_consumption_enabled": True,
                    "tweet_awards_web_tipping_enabled": False,
                    "freedom_of_speech_not_reach_fetch_enabled": True,
                    "standardized_nudges_misinfo": True,
                    "tweet_with_visibility_results_prefer_gql_limited_actions_policy_enabled": True,
                    "longform_notetweets_rich_text_read_enabled": True,
                    "longform_notetweets_inline_media_enabled": True,
                    "responsive_web_enhance_cards_enabled": False
                })
            }
            response = self._request("GET", url, account, params=params)
            data = response.json()
            
            timeline = data.get("data", {}).get("user", {}).get("result", {}).get("timeline_v2", {}).get("timeline", {})
            instructions = timeline.get("instructions", [])
            
            for instr in instructions:
                if instr.get("type") == "TimelineAddEntries":
                    entries = instr.get("entries", [])
                    for entry in entries:
                        entry_id = entry.get("entryId", "")
                        
                        # 【过滤1】跳过非tweet条目（cursor、module、promoted等）
                        if not entry_id.startswith("tweet-"):
                            continue
                        
                        # 【过滤2】通过entryId前缀过滤置顶帖（置顶帖通常为 tweet-0-...）
                        # 注意：这是一种经验性判断，若不准确可结合其他字段
                        if entry_id == "tweet-0" or "-pinned-" in entry_id.lower():
                            continue
                        
                        # 【健壮解析】逐层安全获取tweet对象
                        try:
                            content = entry.get("content", {})
                            if "itemContent" not in content:
                                continue
                            
                            item_content = content.get("itemContent", {})
                            if "tweet_results" not in item_content:
                                continue
                            
                            tweet_results = item_content.get("tweet_results", {})
                            if "result" not in tweet_results:
                                continue
                            
                            tweet = tweet_results.get("result", {})
                            
                            # 【过滤3】通过tweet结构判断转推：若存在 retweeted_status_result 则为转推
                            # 该字段通常在 tweet 层，不在 legacy 层
                            if "retweeted_status_result" in tweet:
                                continue
                            
                            legacy = tweet.get("legacy", {})
                            if not legacy:
                                continue
                            
                            # 【过滤4】跳过回复
                            if legacy.get("in_reply_to_status_id_str"):
                                continue
                            
                            # 提取有效信息
                            tweet_id = tweet.get("rest_id")
                            tweet_text = legacy.get("full_text", "")
                            if tweet_id and tweet_text:
                                return {
                                    "username": username,
                                    "tweet_id": tweet_id,
                                    "tweet_text": tweet_text,
                                    "tweet_link": f"https://x.com/{username}/status/{tweet_id}",
                                    "collected_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                                }
                        except Exception as e:
                            print(f"解析单条tweet失败: {e}，跳过")
                            continue
            
            print(f"@{username} 暂无符合条件的最新原创推文")
            return None
        except Exception as e:
            print(f"获取用户推文异常: {e}")
            return None

    def scan_user_once(self, account_name: Any, username: str) -> Optional[Dict[str, Any]]:
        """只有互动成功至少一项才标记为已处理"""
        latest = self.get_latest_tweet_by_user(account_name, username)
        if not latest:
            return None

        tweet_id = latest["tweet_id"]
        tweet_text = latest["tweet_text"]

        if tweet_id in self.processed_tweet_ids:
            print(f"帖子 {tweet_id} 已处理，跳过")
            return None

        result = self.interact_tweet(
            account_name=account_name,
            tweet_id=tweet_id,
            tweet_text=tweet_text,
            do_like=True,
            do_retweet=True,
            do_comment=True
        )

        if result["liked"] or result["retweeted"] or result["commented"]:
            self.processed_tweet_ids.add(tweet_id)
            self.save_state()
            print(f"✅ 帖子 {tweet_id} 互动完成，已标记为已处理")
        else:
            print(f"❌ 帖子 {tweet_id} 所有互动均失败，不标记为已处理，下次重试")

        return result

    def scan_user_periodically(self, account_name: Any, username: str, interval_sec: int = 30, total_rounds: int = 3):
        print(f"\n===== 开始扫描 @{username} =====")
        print(f"扫描间隔: {interval_sec}s | 扫描次数: {total_rounds}")

        for i in range(total_rounds):
            print(f"\n--- 第 {i + 1}/{total_rounds} 次扫描 ---")
            result = self.scan_user_once(account_name, username)
            if result:
                print("本次处理结果:", result)

            if i < total_rounds - 1:
                time.sleep(interval_sec)

    def scan_users_latest_tweets(self, account_name: Any, usernames: List[str]) -> List[Dict[str, Any]]:
        results = []
        for username in usernames:
            result = self.scan_user_once(account_name, username)
            if result:
                results.append(result)
            time.sleep(random.uniform(2, 5))
        return results


# ===================== 初始化与执行 =====================
def main():
    # 1. 加载并校验账号
    try:
        cookie_list = json.loads(cookie1)
    except json.JSONDecodeError:
        print("❌ cookie1格式错误，请检查JSON语法")
        return

    account = {
        "ct0": next((item["value"] for item in cookie_list if item.get("name") == "ct0"), None),
        "auth_token": next((item["value"] for item in cookie_list if item.get("name") == "auth_token"), None)
    }

    if not account["ct0"] or not account["auth_token"] or "your_" in account["ct0"] or "your_" in account["auth_token"]:
        print("❌ 请先替换cookie1中的your_auth_token和your_ct0为真实值！")
        return

    accounts = {1: account}
    print(f"成功加载账号: {list(accounts.keys())}")

    # 2. 任务配置
    targetname = "定期扫描用户"  # 可选：查看账号 / 指定帖子互动 / 定期扫描用户 / 批量扫描用户
    idx = 0
    tweet_id = "1899999999999999999"
    tweet_text = "Drone supply chain and AI applications are becoming increasingly important in the global market."
    username = "elonmusk"
    usernames = ["elonmusk", "realDonaldTrump", "WhiteHouse"]

    # 3. 执行任务
    bot = TwitterBot(accounts)
    print("\n===== Twitter(X)群控脚本 =====")
    
    if targetname == "查看账号":
        account_list = bot.get_account_names()
        print("\n已加载账号列表:")
        for i, account_id in enumerate(account_list, 1):
            print(f"{i}. 账号ID: {account_id}")

    elif targetname == "指定帖子互动":
        account_list = bot.get_account_names()
        result = bot.interact_tweet(account_list[idx], tweet_id, tweet_text)
        print("\n执行结果:", result)

    elif targetname == "定期扫描用户":
        account_list = bot.get_account_names()
        bot.scan_user_periodically(account_list[idx], username, interval_sec=10, total_rounds=3)

    elif targetname == "批量扫描用户":
        account_list = bot.get_account_names()
        results = bot.scan_users_latest_tweets(account_list[idx], usernames)
        print("\n批量处理结果:")
        for item in results:
            print(item)


if __name__ == "__main__":
    main()