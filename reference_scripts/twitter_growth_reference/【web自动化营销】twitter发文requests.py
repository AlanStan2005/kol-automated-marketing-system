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
thiscookie1=json.loads(cookie1)

from twitter.account import Account
#pip install twitter-api-client#【需要用到美国的IP地址】用github的IP进行发文试了下可以【并不现在python版本】
class TwitterBot:
    """Twitter群控脚本，支持多账号管理和发推文功能"""
    def __init__(self, accounts):
        """
        初始化TwitterBot
        参数:
            cookies_file (str): 存储cookie的文本文件路径
        """
        self.accounts=accounts
    def thistweet(self, account_name, content):
        """
        发送推文
        参数:
            account_name (str): 账号名称
            content (str): 推文内容
        返回:
            bool: 是否发送成功
        """
        if account_name not in self.accounts:
            print(f"账号 {account_name} 不存在")
            return False
        try:
            account = self.accounts[account_name]
            account.tweet(content)
            print(f"账号 {account_name} 发推文成功: {content}")
            return True
        except Exception as e:
            print(f"账号 {account_name} 发推文失败: {str(e)}")
            return False

    def send_direct_message(self, account_name, tweet_id, comment):
        """
        发送私信
        参数:
            account_name (str): 账号名称
            recipient (str): 接收者（用户名，不带@）
            message (str): 私信内容
        返回:
            bool: 是否发送成功
        """
        if account_name not in self.accounts:
            print(f"账号 {account_name} 不存在")
            return False
        
        try:
            account = self.accounts[account_name]
            # 发送私信（根据twitter-api-client的实际方法调整）
            account.send_direct_message(tweet_id, comment)
            print(f"✅ 账号 {account_name} 私信发送成功 -> {tweet_id}: {comment}")
            return True
        except Exception as e:
            print(f"❌ 账号 {account_name} 私信发送失败: {str(e)}")
            return False
    
    def comment_tweet(self, account_name, tweet_id, comment):
        """
        评论指定帖子
        参数:
            account_name (str): 账号名称
            tweet_id (str): 推文ID（帖子链接中的数字部分）
            comment (str): 评论内容
        返回:
            bool: 是否评论成功
        """
        if account_name not in self.accounts:
            print(f"账号 {account_name} 不存在")
            return False
        
        try:
            account = self.accounts[account_name]
            # 评论推文（根据twitter-api-client的实际方法调整）
            account.comment(tweet_id, comment)
            print(f"✅ 账号 {account_name} 评论成功 (推文ID: {tweet_id}): {comment}")
            return True
        except Exception as e:
            print(f"❌ 账号 {account_name} 评论失败: {str(e)}")
            return False
    
    def tweet_all(self, content):
        """
        所有账号发送相同内容的推文
        参数:
            content (str): 推文内容
        返回:
            dict: 每个账号的发送结果
        """
        results = {}
        for account_name in self.accounts:
            results[account_name] = self.thistweet(account_name, content)
        return results
    def get_account_names(self):
        """获取所有已加载账号的名称列表"""
        return list(self.accounts.keys())
    
    
accounts={}
# 使用cookie初始化Account对象
account = Account(cookies={
    "ct0": next((item["value"] for item in thiscookie1 if item.get("name") == "ct0"), None),
    "auth_token": next((item["value"] for item in thiscookie1 if item.get("name") == "auth_token"), None)
    })
accounts[1] = account
accounts[2] = account
print(f"成功加载账号:accounts{accounts}")


# #【任务名称】
# targetname="查看账号"
# targetname="单发推文"
# targetname="群发推文"
targetname="自动私信"
#【账号选择】
idx=0#选择第1个账号
# idx=1#选择第2个账号
# 【目标账号】
tweet_id="carsdotcom"
# 【发文内容】
content = "大家好我们是做无人机组装的中国企业，我们的位置在河北衡水，有极强的劳动力成本优势"
"""主函数"""
# 初始化TwitterBot
bot = TwitterBot(accounts)
# 显示菜单
print("\n===== Twitter群控脚本 =====")
if targetname=="查看账号":
    accounts = bot.get_account_names()
    print("\n已加载账号列表:")
    for i, account in enumerate(accounts, 1):
        print(f"{i}. {account}")
elif targetname=="单发推文":
    accounts = bot.get_account_names()
    print("\n可用账号:")
    bot.thistweet(accounts[idx], content)
elif targetname=="群发推文":
    results = bot.tweet_all(content)
    print("\n发送结果:")
    for account, success in results.items():
        status = "成功" if success else "失败"
        print(f"{account}: {status}")
elif targetname=="自动私信":
    accounts = bot.get_account_names()
    results = bot.send_direct_message(accounts[idx],tweet_id,content)
    print("\n发送结果:",results)



# 1. Tweets相关​
# like（点赞）：对推文表示喜欢
# unlike（取消点赞）：撤销对推文的点赞
# bookmark（收藏）：保存推文至书签
# unbookmark（取消收藏）：从书签移除推文
# pin（置顶）：将推文固定在个人主页顶部
# unpin（取消置顶）：移除置顶推文
# # # tweets
# # account.like(123456)
# # account.unlike(123456)
# # account.bookmark(123456)
# # account.unbookmark(123456)
# # account.pin(123456)
# # account.unpin(123456)
# 2. 用户相关​
# follow（关注）：订阅某用户动态
# unfollow（取消关注）：停止关注某用户
# mute（屏蔽动态）：隐藏某用户的推文（对方不知情）
# unmute（取消屏蔽）：恢复显示某用户动态
# enable_notifications（开启通知）：接收某用户的通知
# disable_notifications（关闭通知）：停止接收某用户通知
# block（拉黑）：禁止某用户互动（对方可见）
# unblock（取消拉黑）：解除拉黑状态
# # # users
# # account.follow(1234)
# # account.unfollow(1234)
# # account.mute(1234)
# # account.unmute(1234)
# # account.enable_notifications(1234)
# # account.disable_notifications(1234)
# # account.block(1234)
# # account.unblock(1234)
# 3. 用户资料相关​
# update_profile_image（更新头像）：修改个人资料图片
# update_profile_banner（更新横幅图）：更换主页顶部背景图
# update_profile_info（更新资料）：编辑个人简介等信息
# # # user profile
# # account.update_profile_image('test.jpg')
# # account.update_profile_banner('test.png')
# # account.update_profile_info(name='Foo Bar', description='test 123', location='Victoria, BC')
# 4. 话题相关​
# follow_topic（关注话题）：订阅话题更新
# unfollow_topic（取消关注话题）：停止关注话题
# # # topics
# # account.follow_topic(111)
# # account.unfollow_topic(111)
# 5. 列表相关​
# create_list（创建列表）：新建用户分组（如“好友列表”）
# update_list（更新列表）：修改列表名称或描述
# update_list_banner（更新列表横幅）：更换列表封面图
# delete_list_banner（删除列表横幅）：移除列表封面图
# add_list_member（添加成员）：将用户加入列表
# remove_list_member（移除成员）：从列表中删除用户
# delete_list（删除列表）：永久移除列表
# pin_list（置顶列表）：将列表固定在个人主页
# unpin_list（取消置顶列表）：移除列表置顶
# update_pinned_lists（更新置顶列表顺序）：调整置顶列表排序
# # # lists
# # account.create_list('My List', 'description of my list', private=False)
# # account.update_list(222, 'My Updated List', 'some updated description', private=False)
# # account.update_list_banner(222, 'test.png')
# # account.delete_list_banner(222)
# # account.add_list_member(222, 1234)
# # account.remove_list_member(222, 1234)
# # account.delete_list(222)
# # account.pin_list(222)
# # account.unpin_list(222)
# 6. 时间线相关​
# home_timeline（主页时间线）：查看关注用户的推文流
# home_latest_timeline（最新时间线）：按实时顺序显示推文
# 7. 书签相关​
# bookmarks（书签）：查看所有收藏的推文
# 8. 私信相关​
# dm_inbox（私信收件箱）：查看收到的私信
# dm_history（私信记录）：查询历史对话
# dm_search（搜索私信）：按关键词查找私信
# dm_delete（删除私信）：移除单条私信
# 9. 定时与草稿推文​
# scheduled_tweets（定时推文）：管理预设发布的推文
# delete_scheduled_tweet（删除定时推文）：取消预定发布
# draft_tweets（草稿推文）：查看未完成的推文草稿
# delete_draft_tweet（删除草稿）：清除草稿内容
# clear_scheduled_tweets（清空定时推文）：一键删除所有预定推文
# clear_draft_tweets（清空草稿）：删除全部草稿
# 10. 设置相关​
# update_settings（更新设置）：调整账户偏好
# update_search_settings（更新搜索设置）：自定义搜索过滤条件
# notifications（通知设置）：管理推送通知类型
# change_password（修改密码）：重置账户密码

# # refresh all pinned lists in this order
# account.update_pinned_lists([222, 111, 333])

# # unpin all lists
# account.update_pinned_lists([])

# # get timelines
# timeline = account.home_timeline()
# latest_timeline = account.home_latest_timeline(limit=500)

# # get bookmarks
# bookmarks = account.bookmarks()

# # get DM inbox metadata
# inbox = account.dm_inbox()

# # get DMs from all conversations
# dms = account.dm_history()

# # get DMs from specific conversations
# dms = account.dm_history(['123456-789012', '345678-901234'])

# # search DMs by keyword
# dms = account.dm_search('test123')

# # delete entire conversation
# account.dm_delete(conversation_id='123456-789012')

# # delete (hide) specific DM
# account.dm_delete(message_id='123456')

# # get all scheduled tweets
# scheduled_tweets = account.scheduled_tweets()

# # delete a scheduled tweet
# account.delete_scheduled_tweet(12345678)

# # get all draft tweets
# draft_tweets = account.draft_tweets()

# # delete a draft tweet
# account.delete_draft_tweet(12345678)

# # delete all scheduled tweets
# account.clear_scheduled_tweets()

# # delete all draft tweets
# account.clear_draft_tweets()

# # example configuration
# account.update_settings({
#     "address_book_live_sync_enabled": False,
#     "allow_ads_personalization": False,
#     "allow_authenticated_periscope_requests": True,
#     "allow_dm_groups_from": "following",
#     "allow_dms_from": "following",
#     "allow_location_history_personalization": False,
#     "allow_logged_out_device_personalization": False,
#     "allow_media_tagging": "none",
#     "allow_sharing_data_for_third_party_personalization": False,
#     "alt_text_compose_enabled": None,
#     "always_use_https": True,
#     "autoplay_disabled": False,
#     "country_code": "us",
#     "discoverable_by_email": False,
#     "discoverable_by_mobile_phone": False,
#     "display_sensitive_media": False,
#     "dm_quality_filter": "enabled",
#     "dm_receipt_setting": "all_disabled",
#     "geo_enabled": False,
#     "include_alt_text_compose": True,
#     "include_mention_filter": True,
#     "include_nsfw_admin_flag": True,
#     "include_nsfw_user_flag": True,
#     "include_ranked_timeline": True,
#     "language": "en",
#     "mention_filter": "unfiltered",
#     "nsfw_admin": False,
#     "nsfw_user": False,
#     "personalized_trends": True,
#     "protected": False,
#     "ranked_timeline_eligible": None,
#     "ranked_timeline_setting": None,
#     "require_password_login": False,
#     "requires_login_verification": False,
#     "sleep_time": {
#         "enabled": False,
#         "end_time": None,
#         "start_time": None
#     },
#     "translator_type": "none",
#     "universal_quality_filtering_enabled": "enabled",
#     "use_cookie_personalization": False,
# })

# # example configuration
# account.update_search_settings({
#     "optInFiltering": True,  # filter nsfw content
#     "optInBlocking": True,  # filter blocked accounts
# })

# notifications = account.notifications()

# account.change_password('old pwd','new pwd')