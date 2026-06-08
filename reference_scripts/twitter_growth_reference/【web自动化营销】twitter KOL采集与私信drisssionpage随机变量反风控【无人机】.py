import os
import random
import time
import csv
from DrissionPage import ChromiumPage, ChromiumOptions



# 1. 获取当前脚本所在的绝对目录
current_dir = os.path.dirname(os.path.abspath(__file__))

# 配置独立浏览器档案

# 指定一个文件夹用来保存小号的登录状态
PROFILE_DIR = os.path.join(current_dir, "X_Profile")

# 2. 拼接文件名
# TARGET_CSV = os.path.join(current_dir, "test_twitter_users.csv")
TARGET_CSV = os.path.join(current_dir, "drone_twitter_users.csv")
HISTORY_FILE = os.path.join(current_dir, "sent_history.txt")

# 打印路径，测试
print(f"📂 当前工作目录: {current_dir}")
print(f"📄 将读取名单: {TARGET_CSV}")

# 核心功能模块

def load_sent_history():
    """读取已发送的历史记录，防止重复发送"""
    if not os.path.exists(HISTORY_FILE):
        return set()
    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
        # 将读取到的账号存入一个集合(Set)，查找速度极快
        return set(line.strip() for line in f)

def save_to_history(handle):
    """将成功发送的账号追加到历史记录中"""
    with open(HISTORY_FILE, "a", encoding="utf-8") as f:
        f.write(handle + "\n")

def generate_dynamic_message(username):
    """动态话术生成器，防止被识别为机器群发"""
    greetings = ["Hi", "Hello", "Hey", "Greetings"]
    compliments = [
        "Really love your drone shots!", 
        "Your recent FPV content is amazing.", 
        "Great aerial photography on your timeline."
    ]
    actions = [
        "Are you open to hardware collaborations?", 
        "Would love to discuss a potential partnership.", 
        "Check your DM, let's connect!"
    ]
    
    # 随机组合成一句完整的话
    greeting = random.choice(greetings)
    compliment = random.choice(compliments)
    action = random.choice(actions)
    
    # 将 CSV 里抓到的昵称融入进去
    return f"{greeting} {username}, {compliment} {action}"

def check_and_login(page):
    """
    检查推特登录状态。如果未登录，则挂起脚本，等待用户手动登录。
    """
    print("🔍 正在检测推特登录状态...")
    page.get('https://x.com')
    
    # 尝试寻找登录后专属的左侧菜单栏元素
    is_logged_in = page.ele('xpath://a[@data-testid="AppTabBar_Profile_Link"]', timeout=3)
    
    if is_logged_in:
        print("✅ 检测到已登录，当前状态良好。")
        return True
    else:
        print("\n⚠️ 未检测到登录状态！")
        print("👉 请在弹出的浏览器窗口中，手动登录要使用的账号。")
        print("⏳ 脚本已挂起... 登录成功后将自动唤醒继续执行。\n")
        
        # 进入循环等待，直到检测到登录成功的标志
        while True:
            time.sleep(3) # 每隔 3 秒看一眼
            # 再次检测该元素
            if page.ele('xpath://a[@data-testid="AppTabBar_Profile_Link"]', timeout=1):
                print("🎉 检测到登录成功！即将开始私信任务。")
                time.sleep(2) # 给页面一点缓冲时间加载完全
                break

def handle_dm_interrupts(page):
    """
    寻找输入框并应对可能的障碍。遇到硬拦截直接跳过。
    """
    print("🔒 正在检测页面状态...")
    
    # ==========================================
    # 检测“需要蓝V认证”的阻拦
    # 使用部分文本匹配
    # 兼顾了中英文界面的可能性
    if page.ele('text:Get verified to message', timeout=1.5) or page.ele('text:认证', timeout=1.5):
        print("🚫 触发平台限制：对方设置了仅接收认证用户(蓝V)的私信！立刻跳过。")
        return None  # 直接返回 None，主程序会continue
    # ==========================================

    # 尝试标准加密状态下的输入框 ID
    chat_input = page.ele('xpath://*[@data-testid="dmComposerTextInput"]', timeout=2)
    
    # 针对“未加密私信”专属 textarea
    if not chat_input:
        chat_input = page.ele('xpath://textarea[@data-testid="dm-composer-textarea"]', timeout=2)

    # 最后保险，直接找带有 "Unencrypted message" 占位符的框
    if not chat_input:
        chat_input = page.ele('xpath://textarea[@placeholder="Unencrypted message"]', timeout=2)

    # 结果反馈
    if chat_input:
        print("✅ 成功锁定聊天输入框！")
        return chat_input
    else:
        print("\n🚧 未能自动定位，请在浏览器中手动点击一下那个输入框。")
        
        wait_rounds = 0 
        while wait_rounds < 15: # 等待45秒，应对手动处理情况
            wait_rounds += 1
            print(f"⏳ (第 {wait_rounds} 次检测) ...")
            time.sleep(3)
            
            # 在死循环里也加上对新 ID 的检测
            chat_input = page.ele('xpath://textarea[@data-testid="dm-composer-textarea"]', timeout=1)
            if chat_input:
                print("🎉 手动处理完成！聊天输入框出现！")
                return chat_input
                
        print("❌ 等待超时。")
        return None


# 自动化执行流程

def main():
    sent_handles = load_sent_history()
    
    # 启动配置改动
    co = ChromiumOptions()
    
    # 1. 指派一个固定端口（比如 9222）
    co.set_local_port(9222) 
    
    # 2. 指定本地文件夹作为浏览器档案
    co.set_user_data_path(PROFILE_DIR) 
    
    # 3. 添加防崩溃和防检测的基础参数
    co.set_argument('--no-sandbox')
    co.set_argument('--disable-gpu')
    
    # 启动浏览器
    try:
        page = ChromiumPage(addr_or_opts=co)
    except Exception as e:
        print(f"❌ 浏览器启动失败，请检查是否仍有旧版本 Chrome 在后台运行。错误信息: {e}")
        return

    # 登录检测
    check_and_login(page)

    with open(TARGET_CSV, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            handle = row["Handle"]
            username = row["Username"]
            
            if handle in sent_handles:
                continue
                
            try:
                # 访问主页
                page.get(f"https://x.com/{handle}")
                time.sleep(random.uniform(3, 6))
                
                # 点击主页的“发私信”按钮
                dm_btn = page.ele('xpath://*[@data-testid="sendDMFromProfile"]', timeout=3)
                if not dm_btn:
                    print(f"⚠️ 无法向 {handle} 发送私信。")
                    continue
                dm_btn.click()
                
                # PIN 码检测与挂起
                chat_input = handle_dm_interrupts(page)
                
                if not chat_input:
                    print("⏩ 无法获取输入框，跳过当前用户。")
                    continue # 如果彻底找不到，就直接跳过这个人
                
                # 动态话术输入
                msg_text = generate_dynamic_message(username)
                chat_input.input(msg_text)
                print(f"✍️ 已输入话术: {msg_text}")
                
                # 发送按钮与空包弹测试锁
                send_btn = page.ele('xpath://*[@data-testid="dmComposerSendButton"]')
                print("🛑 【测试模式】不执行最终的发送点击动作。")
                # 需要发送时对发送按钮执行click()方法即可。 
                
                time.sleep(random.uniform(30, 90))
                print("随机等待结束，准备向下一位用户发送DM。")

            except Exception as e:
                print(f"❌ 处理 {handle} 时发生异常: {e}")
                
    page.quit()

if __name__ == "__main__":
    main()