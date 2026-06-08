# Do you like girls like this
import time
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver import ActionChains
from selenium.webdriver import EdgeOptions
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
def tuite(src,text):#【报错缺少分隔符，json文件格式再读取就没这个问题了】Expecting ',' delimiter: line 140 column 16 (char 3170)
    #cookie是在浏览器插件采集出来的【这里保存为字符粗格式再转json格式】
    #【前缀+r避免转义字符干扰】cookie里面有转义字符会有影响
    cookie=r''' 
[
{
    "domain": ".x.com",
    "hostOnly": false,
    "httpOnly": true,
    "name": "_twitter_sess",
    "path": "/",
    "sameSite": "unspecified",
    "secure": true,
    "session": true,
    "storeId": "0",
    "value": "BAh7BiIKZmxhc2hJQzonQWN0aW9uQ29udHJvbGxlcjo6Rmxhc2g6OkZsYXNo%250ASGFzaHsABjoKQHVzZWR7AA%253D%253D--1164b91ac812d853b877e93ddb612b7471bebc74",
    "id": 1
},
{
    "domain": ".x.com",
    "expirationDate": 1740659390.138646,
    "hostOnly": false,
    "httpOnly": true,
    "name": "att",
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "1-QovaHxh0l45VNzSFs5gcEbWe20yyH9ZN5T5Zf8PL",
    "id": 2
},
{
    "domain": ".x.com",
    "expirationDate": 1774787388.819969,
    "hostOnly": false,
    "httpOnly": true,
    "name": "auth_token",
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "2edbd0ba513b227ba8ff266c5168f5788fadd254",
    "id": 3
},
{
    "domain": ".x.com",
    "expirationDate": 1774787389.408908,
    "hostOnly": false,
    "httpOnly": false,
    "name": "ct0",
    "path": "/",
    "sameSite": "lax",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "8d805eb1f48b7a040aeca1ca820d4d1269315cf3d25f8a87bd1de2036dedbc4254184f1c8e590a94fb694ee643d9ee09b737fad958341764f0bcfdd381125be829d91cd0f9579d3f2391675d0558d566",
    "id": 4
},
{
    "domain": ".x.com",
    "expirationDate": 1755959055.455864,
    "hostOnly": false,
    "httpOnly": false,
    "name": "d_prefs",
    "path": "/",
    "sameSite": "unspecified",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "MToxLGNvbnNlbnRfdmVyc2lvbjoyLHRleHRfdmVyc2lvbjoxMDAw",
    "id": 5
},
{
    "domain": ".x.com",
    "expirationDate": 1774622014.945435,
    "hostOnly": false,
    "httpOnly": false,
    "name": "dnt",
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "1",
    "id": 6
},
{
    "domain": ".x.com",
    "expirationDate": 1740581848.702258,
    "hostOnly": false,
    "httpOnly": false,
    "name": "gt",
    "path": "/",
    "sameSite": "unspecified",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "1894725982948339752",
    "id": 7
},
{
    "domain": ".x.com",
    "expirationDate": 1774622015.748212,
    "hostOnly": false,
    "httpOnly": false,
    "name": "guest_id",
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "v1%3A174040761550088058",
    "id": 8
},
{
    "domain": ".x.com",
    "expirationDate": 1774621456.660593,
    "hostOnly": false,
    "httpOnly": false,
    "name": "guest_id_ads",
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "v1%3A174040704902243758",
    "id": 9
},
{
    "domain": ".x.com",
    "expirationDate": 1774621456.660757,
    "hostOnly": false,
    "httpOnly": false,
    "name": "guest_id_marketing",
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "v1%3A174040704902243758",
    "id": 10
},
{
    "domain": ".x.com",
    "expirationDate": 1774787388.819004,
    "hostOnly": false,
    "httpOnly": true,
    "name": "kdt",
    "path": "/",
    "sameSite": "unspecified",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "Fr16iFL5EhHdtWN7Rb3NEKfleIgXLdJ2vxlnvpt5",
    "id": 11
},
{
    "domain": ".x.com",
    "expirationDate": 1772108992.512112,
    "hostOnly": false,
    "httpOnly": false,
    "name": "personalization_id",
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "\"v1_/7rtLhKIGDnEzBMjauykmw==\"",
    "id": 12
},
{
    "domain": ".x.com",
    "expirationDate": 1772108994.256558,
    "hostOnly": false,
    "httpOnly": false,
    "name": "twid",
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "u%3D773393572724899840",
    "id": 13
},
{
    "domain": "x.com",
    "hostOnly": true,
    "httpOnly": false,
    "name": "lang",
    "path": "/",
    "sameSite": "unspecified",
    "secure": false,
    "session": true,
    "storeId": "0",
    "value": "zh-cn",
    "id": 14
}
]

'''

    print(repr(cookie))  # 打印原始字符串，查看是否有隐藏的特殊字符
    try:
        cookies=json.loads(cookie.strip().replace("\\\\", "\\").replace("\\n", "\n"))
    except Exception as e:
        error_pos=e.pos
        print("错误位置的上下文:", repr(cookie[error_pos-50:error_pos+50]))
    # 定义需要的键的顺序
    cookie_dict={}
    # 按照定义的顺序遍历并添加到字典
    for cookie in cookies:
        cookie_dict[cookie["name"]]=cookie["value"]
    print(cookie_dict)

    options=EdgeOptions()
    # 打开参数【避免模拟的时候被平台识别为机器人】
    options.add_experimental_option('excludeSwitches', ['enable-automation']) # 避免终端下执行代码报警告
    # options.add_argument("--headless")  # 开启无头模式【linux系统下需要指定浏览器引擎的路径】
    # options.add_argument("--disable-gpu")
    #启动
    driver=webdriver.Edge(options=options)
    wait=WebDriverWait(driver,1)
    # 刷新页面以应用Cookies【推特有特殊性在于其在VPN网络上登录时会验证发布者是否是真实的人】
    driver.get('https://twitter.com/home')
    # 加载Cookies
    for name, value in cookie_dict.items():
        print(name,value)
        driver.add_cookie({
            'name': name,
            'value': value,
            # 'domain': 'x.com'#小红书需要添加这个才能自动化否则还得登录
        })
    # 重新加载或访问目标网页【跳转到发推文页面】
    driver.get("https://twitter.com/compose/post")
    print("等待登录完毕")
    time.sleep(2) # 等待页面加载

    # # #【不能自动化上传图片否则会报错】
    # # try:
    # # 等待页面加载完成
    # wait=WebDriverWait(driver, 2)
    # wait.until(EC.presence_of_element_located((By.XPATH, '//*[@id="layers"]/div[2]/div/div/div/div/div/div[2]/div[2]/div/div/div/div[3]/div[2]/div[1]/div/div/div/div[2]/div[2]/div/div/nav/div/div[2]/div/div[1]/div/input')))
    # # 上传图片
    # upload_button=driver.find_element(By.XPATH, '//*[@id="layers"]/div[2]/div/div/div/div/div/div[2]/div[2]/div/div/div/div[3]/div[2]/div[1]/div/div/div/div[2]/div[2]/div/div/nav/div/div[2]/div/div[1]/div/input')
    # upload_button.send_keys(src)
    # # except:
    # #     print("推特上传图片报错")

    try:
        # 等待登录完成
        driver.implicitly_wait(2)  # 等待10秒
        tweet_box=driver.find_element(By.XPATH, ".//div[@data-testid='tweetTextarea_0']") # 【这个位置输出是文字信息】使用 By.XPATH 来定位推文输入框
        # print("获取推文输入框",tweet_box,type(tweet_box),tweet_box.text)
        # tweet_box.send_keys("大家好,这是我通过自动化工具发表的推文!")
        print("获取推文输入框",tweet_box,type(tweet_box))
        tweet_box.send_keys(text)

        # 【有两个按钮使用第二个才是发布，第一个是添加其他内容】
        tweet_box_return=driver.find_element(By.XPATH,
                                            '//*[@id="layers"]/div[2]/div/div/div/div/div/div[2]/div[2]/div/div/div/div[3]/div[2]/div[1]/div/div/div/div[2]/div[2]/div/div/div/button[2]'
                                            ) # 【这个位置输出是文字信息】使用 By.XPATH 来定位推文输入框
        time.sleep(1)  # 等待推文发布
        tweet_box_return.send_keys(Keys.RETURN)# 模拟按下回车键发布推文tweetButtonInline
    except:
        print("推文发送报错")

    time.sleep(5000) # 等待页面加载
    # 关闭浏览器
    driver.quit()


#cookie处理
import os
# 获取当前文件的完整路径
current_file_path=os.path.abspath(__file__)
# 获取当前文件所在的目录
current_dir=os.path.dirname(current_file_path)
print("current_dir",current_dir)
# 使用 os.chdir() 切换到任务文件夹【这样就不用频繁切换文件夹了直接在vscode编译器即可执行】
os.chdir(f"{current_dir}")

import threading
for file_name in os.listdir("./"):
    if (file_name.endswith(".png"))or(file_name.endswith(".jpg")):
        print(file_name)
        src=f"{current_dir}/{file_name}"
        text="这样的姐姐是不是你的菜"
        # 创建两个线程，分别运行不同的测试
        thread1=threading.Thread(target=tuite,
                                    args=(
                                        src,#推特无法推送图片
                                        text,#args是一个元组，即使只有一个参数也要加上逗号。
                                        ))
        # 启动线程
        thread1.start()
        # 等待线程完成【如果这里取消了会导致同名线程的冲突】
        thread1.join()
