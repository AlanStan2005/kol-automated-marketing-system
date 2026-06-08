"""
KOL 自动私信脚本 - 读取采集到的 KOL CSV，自动发送私信
依赖: pip install twitter-api-client
注意: twitter-api-client 建议使用美国 IP
"""
import os
import glob
import csv
import random
import json
from time import sleep

# 获取脚本所在目录，CSV 在上级目录（与脚本同级或上级）
script_dir = os.path.dirname(os.path.abspath(__file__))
project_dir = os.path.dirname(script_dir)  # 【社交媒体】数据采集案例
os.chdir(project_dir)

# ===== 配置 =====
# 私信内容（请根据业务修改）
DM_MESSAGE = """Hi! We noticed your expertise in drones/military. We offer quality drone parts and motors. Would you be interested in collaboration? Feel free to reply for more info."""

# Cookie 文件路径：根据 CSV 所在目录推断（CSV 和 twitter多账号发文 同属项目根目录）

# 发送间隔（秒），降低风控
SEND_INTERVAL = (8, 15)

# 发送数量限制：None=全部发送
MAX_SEND = None

# 每个关键词 CSV 的文件名模式
CSV_PATTERN = "*_twitter_users.csv"


def load_kol_from_csv():
    """从所有 KOL CSV 中加载用户，去重，过滤无 UserId。返回 (users, csv_base_dir)"""
    all_users = []
    seen_ids = set()

    search_dirs = [project_dir, script_dir, os.getcwd()]
    csv_files = []
    for d in search_dirs:
        csv_files.extend(glob.glob(os.path.join(d, CSV_PATTERN)))
    csv_files = list(dict.fromkeys(csv_files))

    csv_base_dir = os.path.dirname(csv_files[0]) if csv_files else project_dir

    if not csv_files:
        print(f"[警告] 未找到 CSV 文件，搜索路径: {search_dirs}")

    for csv_path in csv_files:
        try:
            with open(csv_path, "r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                rows = list(reader)
                for row in rows:
                    user_id = (row.get("UserId") or row.get("user_id") or "").strip()
                    if not user_id or not user_id.isdigit():
                        continue
                    uid = int(user_id)
                    if uid in seen_ids:
                        continue
                    seen_ids.add(uid)
                    all_users.append({
                        "handle": row.get("Handle", ""),
                        "username": row.get("Username", ""),
                        "bio": row.get("Bio", ""),
                        "user_id": uid,
                    })
        except Exception as e:
            print(f"[警告] 读取 {csv_path} 失败: {e}")

    return all_users, csv_base_dir

#pip install twitter-api-client#【需要用到美国的IP地址】用github的IP进行发文试了下可以【并不现在python版本】
def main():
    from twitter.account import Account

    print(f"[路径] 项目目录: {project_dir}")
    users, csv_base_dir = load_kol_from_csv()
    cookies_path = os.path.join(csv_base_dir, "twitter多账号发文", "twitter_cookies.json")
    if MAX_SEND:
        users = users[:MAX_SEND]
        print(f"共加载 {len(users)} 个有效 KOL（已限制为前 {MAX_SEND} 个）")
    else:
        print(f"共加载 {len(users)} 个有效 KOL（已去重、已过滤无 UserId）")

    if not users:
        print("[错误] 没有可发送的用户，请先运行 KOL 采集脚本")
        return

    # 加载 Cookie（与 CSV 同目录下的 twitter多账号发文/）
    if not os.path.exists(cookies_path):
        print(f"[错误] Cookie 文件不存在: {cookies_path}")
        print("请确保 twitter_cookies.json 在 twitter多账号发文 文件夹内")
        return

    with open(cookies_path, "r", encoding="utf-8") as f:
        accounts_data = json.load(f)

    # 使用第一个账号
    account_name = list(accounts_data.keys())[0]
    cookies = accounts_data[account_name]
    account = Account(cookies=cookies)
    print(f"使用账号: {account_name}")

    # 发送私信
    success = 0
    fail = 0
    for i, u in enumerate(users):
        try:
            account.dm(DM_MESSAGE, [u["user_id"]])
            success += 1
            print(f"[{i+1}/{len(users)}] 已发送 @{u['username']} (id:{u['user_id']})")
        except Exception as e:
            fail += 1
            print(f"[{i+1}/{len(users)}] @{u['username']} 失败: {e}")

        if i + 1 < len(users):
            sec = random.uniform(*SEND_INTERVAL)
            print(f"  等待 {sec:.1f}s...")
            sleep(sec)

    print(f"\n完成: 成功 {success}，失败 {fail}")


if __name__ == "__main__":
    main()
