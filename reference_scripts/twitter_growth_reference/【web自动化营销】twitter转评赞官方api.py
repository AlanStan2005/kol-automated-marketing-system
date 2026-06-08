#1. 基础配置模块
import requests
import json
import time
import random
from typing import Dict, List, Optional
import logging
from datetime import datetime, timedelta
import os
from openai import OpenAI
import schedule

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class TwitterConfig:
    """推特API配置类"""
    
    def __init__(self):
        # 推特API认证信息（需要替换为实际值）
        self.bearer_token = os.getenv("X_BEARER_TOKEN", "")
        self.api_key = os.getenv("X_API_KEY", "")
        self.api_secret = os.getenv("X_API_SECRET", "")
        self.access_token = os.getenv("X_ACCESS_TOKEN", "")
        self.access_token_secret = os.getenv("X_ACCESS_TOKEN_SECRET", "")
        
        # API端点
        self.base_url = "https://api.twitter.com/2"
        self.upload_url = "https://upload.twitter.com/1.1/media/upload.json"
        
        # AI配置（使用OpenAI为例）
        self.openai_api_key = os.getenv("OPENAI_API_KEY", "")
        self.ai_model = "gpt-3.5-turbo"  # 或 "gpt-4"
        
        # 请求头
        self.headers = {
            "Authorization": f"Bearer {self.bearer_token}",
            "Content-Type": "application/json"
        }

#2. AI评论生成模块
class AICommentGenerator:
    """AI评论生成器"""
    
    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo"):
        self.client = OpenAI(api_key=api_key)
        self.model = model
        
    def generate_comment(self, tweet_text: str, tweet_context: Dict = None) -> str:
        """
        根据帖子内容生成智能评论
        
        Args:
            tweet_text: 帖子文本内容
            tweet_context: 帖子上下文信息（如作者、话题等）
        
        Returns:
            生成的评论内容
        """
        try:
            # 构建提示词
            prompt = self._build_comment_prompt(tweet_text, tweet_context)
            
            # 调用AI生成评论
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一个活跃的社交媒体用户，善于发表有深度、有趣且相关的评论。评论要自然、友好，长度控制在50-200字之间。"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=150,
                temperature=0.8
            )
            
            comment = response.choices[0].message.content.strip()
            return comment
            
        except Exception as e:
            logger.error(f"AI评论生成失败: {e}")
            return self._get_fallback_comment()
    
    def _build_comment_prompt(self, tweet_text: str, context: Dict = None) -> str:
        """构建评论生成的提示词"""
        prompt = f"请为以下推特内容生成一条合适的评论：\n\n{tweet_text}\n\n"
        
        if context:
            if context.get('author'):
                prompt += f"作者：@{context['author']}\n"
            if context.get('topic'):
                prompt += f"话题：{context['topic']}\n"
                
        prompt += "\n要求：\n1. 评论要相关且有深度\n2. 语气自然友好\n3. 避免陈词滥调\n4. 可以表达赞同、补充观点或提出问题"
        
        return prompt
    
    def _get_fallback_comment(self) -> str:
        """备用评论（当AI不可用时）"""
        fallbacks = [
            "很有意思的观点，感谢分享！",
            "这个内容很有深度，值得思考。",
            "完全赞同！说得太好了。",
            "感谢分享，学到了新知识。",
            "很棒的见解，期待更多内容。"
        ]
        return random.choice(fallbacks)

#3. 推特交互核心模块
class TwitterInteraction:
    """推特交互核心类"""
    
    def __init__(self, config: TwitterConfig):
        self.config = config
        self.ai_commenter = AICommentGenerator(
            api_key=config.openai_api_key,
            model=config.ai_model
        )
        self.session = requests.Session()
        self.session.headers.update(config.headers)
        
    def get_tweet_details(self, tweet_id: str) -> Dict:
        """获取帖子详细信息"""
        try:
            url = f"{self.config.base_url}/tweets/{tweet_id}"
            params = {
                "expansions": "author_id,attachments.media_keys",
                "tweet.fields": "created_at,public_metrics,context_annotations,entities"
            }
            
            response = self.session.get(url, params=params)
            response.raise_for_status()
            return response.json()
            
        except Exception as e:
            logger.error(f"获取帖子详情失败: {e}")
            return None
    
    def like_tweet(self, tweet_id: str) -> bool:
        """点赞帖子"""
        try:
            url = f"{self.config.base_url}/users/{self.config.user_id}/likes"
            payload = {"tweet_id": tweet_id}
            
            response = self.session.post(url, json=payload)
            response.raise_for_status()
            logger.info(f"成功点赞帖子: {tweet_id}")
            return True
            
        except Exception as e:
            logger.error(f"点赞失败: {e}")
            return False
    
    def retweet(self, tweet_id: str) -> bool:
        """转发帖子"""
        try:
            url = f"{self.config.base_url}/users/{self.config.user_id}/retweets"
            payload = {"tweet_id": tweet_id}
            
            response = self.session.post(url, json=payload)
            response.raise_for_status()
            logger.info(f"成功转发帖子: {tweet_id}")
            return True
            
        except Exception as e:
            logger.error(f"转发失败: {e}")
            return False
    
    def comment_on_tweet(self, tweet_id: str, comment_text: str) -> bool:
        """评论帖子"""
        try:
            url = f"{self.config.base_url}/tweets"
            payload = {
                "text": comment_text,
                "reply": {"in_reply_to_tweet_id": tweet_id}
            }
            
            response = self.session.post(url, json=payload)
            response.raise_for_status()
            logger.info(f"成功评论帖子: {tweet_id}")
            return True
            
        except Exception as e:
            logger.error(f"评论失败: {e}")
            return False
    
    def interact_with_tweet(self, tweet_id: str, actions: List[str], 
                           generate_ai_comment: bool = True) -> Dict:
        """
        对单个帖子执行互动操作
        
        Args:
            tweet_id: 帖子ID
            actions: 要执行的操作列表 ['like', 'retweet', 'comment']
            generate_ai_comment: 是否生成AI评论
        
        Returns:
            操作结果字典
        """
        results = {
            "tweet_id": tweet_id,
            "success": False,
            "actions": {},
            "error": None
        }
        
        try:
            # 获取帖子详情（用于生成评论）
            tweet_details = None
            if generate_ai_comment and 'comment' in actions:
                tweet_details = self.get_tweet_details(tweet_id)
                
            # 执行各个操作
            for action in actions:
                if action == 'like':
                    results['actions']['like'] = self.like_tweet(tweet_id)
                    
                elif action == 'retweet':
                    results['actions']['retweet'] = self.retweet(tweet_id)
                    
                elif action == 'comment':
                    if generate_ai_comment and tweet_details:
                        # 使用AI生成评论
                        tweet_text = tweet_details.get('data', {}).get('text', '')
                        comment = self.ai_commenter.generate_comment(tweet_text)
                    else:
                        comment = self._get_default_comment()
                    
                    results['actions']['comment'] = self.comment_on_tweet(tweet_id, comment)
                    results['comment_text'] = comment
            
            # 检查是否所有操作都成功
            results['success'] = all(results['actions'].values())
            
        except Exception as e:
            logger.error(f"互动操作失败: {e}")
            results['error'] = str(e)
            
        return results
    
    def _get_default_comment(self) -> str:
        """获取默认评论"""
        default_comments = [
            "感谢分享！",
            "很有见地，支持一下！",
            "内容很棒，期待更多！",
            "学习了，谢谢！"
        ]
        return random.choice(default_comments)

#4. 用户监控与自动互动模块
class TwitterUserMonitor:
    """推特用户监控器"""
    
    def __init__(self, twitter_interaction: TwitterInteraction):
        self.interaction = twitter_interaction
        self.monitored_users = {}  # {user_id: {'last_tweet_id': '', 'last_check': timestamp}}
        self.processed_tweets = set()  # 已处理的帖子ID集合
        
    def add_user_to_monitor(self, user_id: str, username: str = None):
        """添加要监控的用户"""
        self.monitored_users[user_id] = {
            'username': username,
            'last_tweet_id': None,
            'last_check': None,
            'actions': ['like', 'comment']  # 默认执行的操作
        }
        logger.info(f"添加监控用户: {username or user_id}")
        
    def get_user_timeline(self, user_id: str, max_results: int = 10) -> List[Dict]:
        """获取用户的最新帖子"""
        try:
            url = f"{self.interaction.config.base_url}/users/{user_id}/tweets"
            params = {
                "max_results": max_results,
                "tweet.fields": "created_at,public_metrics,context_annotations",
                "exclude": "retweets,replies"  # 排除转推和回复
            }
            
            response = self.interaction.session.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            return data.get('data', [])
            
        except Exception as e:
            logger.error(f"获取用户时间线失败: {e}")
            return []
    
    def should_interact_with_tweet(self, tweet: Dict, user_config: Dict) -> bool:
        """判断是否应该与帖子互动"""
        # 检查是否已处理
        if tweet['id'] in self.processed_tweets:
            return False
            
        # 检查是否是新的帖子
        if user_config['last_tweet_id'] == tweet['id']:
            return False
            
        # 可以添加更多过滤条件，如：
        # - 帖子类型（文本/图片/视频）
        # - 关键词过滤
        # - 互动率阈值等
        
        return True
    
    def scan_and_interact(self):
        """扫描监控用户的最新帖子并进行互动"""
        logger.info("开始扫描监控用户的最新帖子...")
        
        for user_id, user_config in self.monitored_users.items():
            try:
                # 获取用户最新帖子
                timeline = self.get_user_timeline(user_id, max_results=5)
                
                if not timeline:
                    continue
                    
                # 更新最后处理的帖子ID
                latest_tweet = timeline[0]
                user_config['last_tweet_id'] = latest_tweet['id']
                user_config['last_check'] = datetime.now()
                
                # 处理每个帖子
                for tweet in timeline:
                    if self.should_interact_with_tweet(tweet, user_config):
                        logger.info(f"处理帖子: {tweet['id']} - {tweet['text'][:50]}")
                        
                        # 执行互动
                        result = self.interaction.interact_with_tweet(
                            tweet_id=tweet['id'],
                            actions=user_config['actions'],
                            generate_ai_comment=True
                        )
                        
                        if result['success']:
                            self.processed_tweets.add(tweet['id'])
                            logger.info(f"成功互动: {result}")
                        else:
                            logger.warning(f"互动失败: {result.get('error')}")
                        
                        # 避免请求过快，添加延迟
                        time.sleep(random.uniform(2, 5))
                        
            except Exception as e:
                logger.error(f"处理用户 {user_id} 时出错: {e}")
                
        logger.info("扫描完成")

#5. 定时任务调度器
class TwitterAutoBot:
    """推特自动机器人"""
    
    def __init__(self, config: TwitterConfig):
        self.config = config
        self.interaction = TwitterInteraction(config)
        self.monitor = TwitterUserMonitor(self.interaction)
        
    def setup_monitoring(self, users: List[Dict]):
        """
        设置监控用户列表
        
        Args:
            users: 用户列表，每个元素包含 {'user_id': '', 'username': '', 'actions': []}
        """
        for user in users:
            self.monitor.add_user_to_monitor(
                user_id=user['user_id'],
                username=user.get('username')
            )
            
            # 自定义操作
            if user.get('actions'):
                self.monitor.monitored_users[user['user_id']]['actions'] = user['actions']
    
    def run_once(self):
        """执行一次扫描互动"""
        self.monitor.scan_and_interact()
    
    def start_scheduler(self, interval_minutes: int = 30):
        """
        启动定时任务
        
        Args:
            interval_minutes: 扫描间隔（分钟）
        """
        # 设置定时任务
        schedule.every(interval_minutes).minutes.do(self.run_once)
        
        logger.info(f"启动定时任务，每 {interval_minutes} 分钟扫描一次")
        
        while True:
            try:
                schedule.run_pending()
                time.sleep(60)  # 每分钟检查一次
            except KeyboardInterrupt:
                logger.info("停止定时任务")
                break
            except Exception as e:
                logger.error(f"调度器错误: {e}")
                time.sleep(60)

#6. 使用示例
def main():
    """主函数示例"""
    
    # 1. 初始化配置
    config = TwitterConfig()
    
    # 设置用户ID（你的推特用户ID）
    config.user_id = "YOUR_TWITTER_USER_ID"
    
    # 2. 创建机器人
    bot = TwitterAutoBot(config)
    
    # 3. 设置要监控的用户
    monitored_users = [
        {
            'user_id': '123456789',  # 目标用户ID
            'username': 'elonmusk',  # 用户名（可选）
            'actions': ['like', 'comment']  # 只点赞和评论，不转发
        },
        {
            'user_id': '987654321',
            'username': 'some_influencer',
            'actions': ['like', 'retweet', 'comment']  # 全部互动
        }
    ]
    
    bot.setup_monitoring(monitored_users)
    
    # 4. 执行方式一：单次扫描
    print("执行单次扫描...")
    bot.run_once()
    
    # 5. 执行方式二：定时任务（每30分钟扫描一次）
    print("启动定时任务...")
    bot.start_scheduler(interval_minutes=30)
    
    # 6. 单独对特定帖子进行互动
    specific_tweet_id = "1234567890"
    result = bot.interaction.interact_with_tweet(
        tweet_id=specific_tweet_id,
        actions=['like', 'comment'],
        generate_ai_comment=True
    )
    print(f"互动结果: {result}")

if __name__ == "__main__":
    main()

# 7. 配置文件示例（config.yaml）
CONFIG_YAML_EXAMPLE = r"""
twitter:
  bearer_token: "YOUR_BEARER_TOKEN"
  api_key: "YOUR_API_KEY"
  api_secret: "YOUR_API_SECRET"
  access_token: "YOUR_ACCESS_TOKEN"
  access_token_secret: "YOUR_ACCESS_TOKEN_SECRET"
  user_id: "YOUR_USER_ID"

ai:
  provider: "openai"
  api_key: "YOUR_OPENAI_API_KEY"
  model: "gpt-3.5-turbo"
  temperature: 0.8
  max_tokens: 150

monitoring:
  interval_minutes: 30
  users:
    - user_id: "123456789"
      username: "example_user"
      actions: ["like", "comment"]
      max_tweets_per_scan: 5
    - user_id: "987654321"
      username: "example"
      actions: ["like", "retweet", "comment"]
      max_tweets_per_scan: 3

safety:
  min_interval_seconds: 5
  max_actions_per_hour: 50
  blacklist_keywords: ["spam", "scam"]
"""
