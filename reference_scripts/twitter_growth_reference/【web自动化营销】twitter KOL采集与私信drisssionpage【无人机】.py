import os
current_file_path=os.path.abspath(__file__)
current_dir=os.path.dirname(current_file_path)
print("current_dir",current_dir)
os.chdir(f"{current_dir}")

from DrissionPage import ChromiumPage, ChromiumOptions
from time import sleep
import csv
import random
import json
from datetime import datetime
from urllib.parse import quote

# ===== 配置区域（可修改）=====

# 搜索无人机相关 + 军队
keywords = [
    "drone",
    "drone motor",
    "drone parts",
    "drone procurement",
    "military drone",
    "无人机",
    "无人机电机",
    "无人机零件",
    "无人机采购",
    "军队",
]

# 私信话术
DM_MESSAGE = """Hi! We are a professional drone parts supplier from China, offering high-quality drone motors, frames, propellers, and accessories at competitive prices. 

We support OEM/ODM and bulk orders. Feel free to reach out if you're interested!

WhatsApp: +86-xxx-xxxx-xxxx
Email: your_email@example.com"""

# 是否启用私信功能（True=采集后自动私信，False=仅采集不私信）
ENABLE_DM = True

# 每个关键词滚动次数（越多采集越多，但耗时越长）
SCROLL_TIMES = 5

# 每轮私信之间的等待时间范围（秒），防止风控
DM_DELAY_MIN = 30
DM_DELAY_MAX = 60

# ===== Cookie 配置=====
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

# ===== 打开 X 并注入 Cookie =====
driver.get('https://x.com')
sleep(3)

# ===== 准备汇总文件和日志文件 =====
all_kol_file = "all_drone_kol.csv"
dm_log_file = "dm_sent_log.csv"

# 读取已私信过的用户（去重用）
dm_sent_set = set()
if os.path.exists(dm_log_file):
    with open(dm_log_file, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)  # 跳过表头
        for row in reader:
            if row:
                dm_sent_set.add(row[0])  # 第一列是Username(@handle)

# 汇总去重用
all_kol_set = set()
all_kol_list = []

# 如果汇总文件已存在，读取已有数据
if os.path.exists(all_kol_file):
    with open(all_kol_file, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if row:
                all_kol_set.add(row[0])  # Username列去重
                all_kol_list.append(row)
                print(all_kol_list)
print("汇总文件已经整理")

# # ===== 第一阶段：多关键词搜索采集 KOL =====
# print("\n" + "="*60)
# print("第一阶段：KOL 采集")
# print("="*60)

# for kw in keywords:
#     print(f"\n{'='*40}")
#     print(f"正在采集关键词: {kw}")
#     print(f"{'='*40}")

#     # URL编码关键词
#     search_url = f"https://x.com/search?q={quote(kw)}&src=typed_query&f=user"
#     driver.get(search_url)
#     sleep(5)

#     # 微调滚动
#     for _ in range(SCROLL_TIMES):
#         driver.scroll.down(random.randint(800, 1200))
#         sleep(random.uniform(3, 5))
#     # 获取用户卡片
#     cards = driver.eles('xpath://div[@data-testid="cellInnerDiv"]')
#     print(f"共找到 {len(cards)} 个用户卡片")
#     # 保存单关键词结果
#     safe_kw = kw.replace(" ", "_")
#     kw_file = f"{safe_kw}_twitter_kol.csv"
#     kw_count = 0
#     with open(kw_file, "w", encoding="utf-8", newline="") as f:
#         writer = csv.writer(f)
#         writer.writerow(["Username", "Handle", "Bio", "ProfileURL", "Keyword"])
#         for card in cards:
#             try:
#                 username_ele = card.ele('xpath:.//span[contains(text(),"@")]', timeout=2)
#                 handle_ele = card.ele('xpath:.//div[@dir="ltr"]//span[not(contains(text(),"@"))]', timeout=2)
#                 if not username_ele or not handle_ele:
#                     continue
#                 username = username_ele.text.strip()
#                 handle = handle_ele.text.strip()
#                 # 提取@后面的纯用户名，用于构造Profile URL
#                 clean_username = username.replace("@", "").strip()
#                 profile_url = f"https://x.com/{clean_username}"
#                 bio = ""
#                 for div in card.eles('xpath:.//div[@dir="auto"]'):
#                     txt = div.text.strip()
#                     if txt and not txt.startswith("@") and txt != handle:
#                         bio = txt
#                         break
#                 print(f"  {handle} | {username} | {bio[:50]}...")
#                 writer.writerow([username, handle, bio, profile_url, kw])
#                 kw_count += 1
#                 # 汇总去重
#                 if username not in all_kol_set:
#                     all_kol_set.add(username)
#                     all_kol_list.append([username, handle, bio, profile_url, kw])
#             except Exception as e:
#                 print(f"  解析失败: {e}")
#     print(f"关键词 [{kw}] 采集完成，共 {kw_count} 个KOL，已保存：{kw_file}")

# # ===== 保存汇总文件 =====
# with open(all_kol_file, "w", encoding="utf-8", newline="") as f:
#     writer = csv.writer(f)
#     writer.writerow(["Username", "Handle", "Bio", "ProfileURL", "Keyword"])
#     for row in all_kol_list:
#         writer.writerow(row)

# print(f"\n{'='*60}")
# print(f"采集汇总：共 {len(all_kol_list)} 个不重复KOL，已保存：{all_kol_file}")
# print(f"{'='*60}")



# ===== 第二阶段：自动私信 KOL =====
if ENABLE_DM:
    print(f"\n{'='*60}")
    print("第二阶段：自动私信 KOL")
    print(f"{'='*60}")

    # 准备私信日志文件（追加模式）
    dm_log_exists = os.path.exists(dm_log_file)
    dm_log_f = open(dm_log_file, "a", encoding="utf-8", newline="")
    dm_writer = csv.writer(dm_log_f)
    if not dm_log_exists:
        dm_writer.writerow(["Username", "Handle", "Status", "Timestamp"])

    dm_success = 0
    dm_fail = 0
    dm_skip = 0

    for kol in all_kol_list:
        username = kol[0]  # @xxx
        handle = kol[1]
        clean_username = username.replace("@", "").strip()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # 跳过已私信过的用户
        if username in dm_sent_set:
            print(f"  跳过（已私信过）: {username}")
            dm_skip += 1
            continue

        print(f"\n  正在私信: {handle} ({username})")

        try:
            # 方法1：通过URL直接进入私信页面
            # 访问用户主页
            profile_url = f"https://x.com/{clean_username}"
            driver.get(profile_url)
            sleep(random.uniform(3, 5))

            # 尝试点击私信按钮（邮件图标）
            dm_btn = None
            try:
                # Twitter 私信按钮的 data-testid
                dm_btn = driver.ele('xpath://button[@data-testid="sendDMFromProfile"]', timeout=5)
            except:
                pass

            if not dm_btn:
                try:
                    # 备选：通过aria-label查找
                    dm_btn = driver.ele('xpath://button[@aria-label="Message"]', timeout=3)
                except:
                    pass

            if not dm_btn:
                try:
                    # 备选：通过更多按钮里的Message选项
                    # 先点击 ... 更多按钮
                    more_btn = driver.ele('xpath://button[@data-testid="userActions"]', timeout=3)
                    if more_btn:
                        more_btn.click()
                        sleep(1)
                        # 在下拉菜单中找 "发送私信" 或 "Send Direct Message"
                        dm_menu = driver.ele('xpath://div[@role="menuitem"]//span[contains(text(),"Message") or contains(text(),"私信") or contains(text(),"Send")]', timeout=3)
                        if dm_menu:
                            dm_menu.click()
                            sleep(2)
                            dm_btn = True  # 标记已进入DM页面
                except:
                    pass
            if dm_btn and dm_btn is not True:
                dm_btn.click()
                sleep(random.uniform(2, 4))
            if not dm_btn:
                print(f"  未找到私信按钮（可能未互关）: {username}")
                dm_writer.writerow([username, handle, "无法私信-未找到按钮", timestamp])
                dm_fail += 1
                continue
            # 在私信输入框中输入话术
            sleep(2)
            msg_box = None
            try:
                msg_box = driver.ele('xpath://div[@data-testid="dmComposerTextInput"]', timeout=5)
            except:
                pass
            if not msg_box:
                try:
                    # 备选定位方式
                    msg_box = driver.ele('xpath://div[@role="textbox"][@data-testid="dmComposerTextInput"]', timeout=3)
                except:
                    pass

            if not msg_box:
                try:
                    # 再次备选
                    msg_box = driver.ele('xpath://div[contains(@class,"DraftEditor")]//div[@role="textbox"]', timeout=3)
                except:
                    pass
            if not msg_box:
                print(f"  未找到私信输入框: {username}")
                dm_writer.writerow([username, handle, "无法私信-未找到输入框", timestamp])
                dm_fail += 1
                continue
            # 输入私信内容（逐行输入模拟真人）
            msg_box.click()
            sleep(0.5)
            # 使用input方法输入文本
            msg_box.input(DM_MESSAGE)
            sleep(1)
            # 点击发送按钮
            send_btn = None
            try:
                send_btn = driver.ele('xpath://button[@data-testid="dmComposerSendButton"]', timeout=5)
            except:
                pass
            if not send_btn:
                try:
                    send_btn = driver.ele('xpath://div[@role="button"][@data-testid="dmComposerSendButton"]', timeout=3)
                except:
                    pass
            if send_btn:
                send_btn.click()
                sleep(2)
                print(f"  私信发送成功: {username}")
                dm_writer.writerow([username, handle, "发送成功", timestamp])
                dm_sent_set.add(username)
                dm_success += 1
            else:
                print(f"  未找到发送按钮: {username}")
                dm_writer.writerow([username, handle, "无法私信-未找到发送按钮", timestamp])
                dm_fail += 1
        except Exception as e:
            print(f"  私信失败: {username}, 错误: {e}")
            dm_writer.writerow([username, handle, f"异常-{str(e)[:50]}", timestamp])
            dm_fail += 1
        # 随机等待，防止风控
        wait_time = random.uniform(DM_DELAY_MIN, DM_DELAY_MAX)
        print(f"  等待 {wait_time:.1f} 秒后继续...")
        sleep(wait_time)
    dm_log_f.close()
    print(f"\n{'='*60}")
    print(f"私信汇总：成功 {dm_success} | 失败 {dm_fail} | 跳过 {dm_skip}")
    print(f"私信日志已保存：{dm_log_file}")
    print(f"{'='*60}")

else:
    print("\n私信功能已关闭（ENABLE_DM=False），仅完成采集。")


print("\n所有任务执行完毕")
driver.close()
