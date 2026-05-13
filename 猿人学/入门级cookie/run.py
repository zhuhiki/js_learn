
import execjs
import requests
import re



def get_cookie():
    # 1. 先获取动态 JS 代码
    cookies_tmp = {
    "HMACCOUNT": "A35B15993DAC6AD7",
    "Hm_lvt_434c501fe98c1a8ec74b813751d4e3e3": "1775452768",
    "Hm_lpvt_434c501fe98c1a8ec74b813751d4e3e3": "1775452768",
    "Hm_lvt_f80b2b389f44bbfb3bfe1704817d44e0": "1775808273",
    "m": "2c6453d8c7e504c706fc98c30d666f2b|1776582123292",
    "sessionid": "9d6w9vndsxow882zdfanchal0fkngq2h",
    "Hm_lpvt_f80b2b389f44bbfb3bfe1704817d44e0": "1778238883",
}

    cookie_res = requests.get(
        'https://match.yuanrenxue.cn/api2/13',

        cookies=cookies_tmp
    )

    # 保存原始 JS（可选，也可以直接读 text）
    raw_js = cookie_res.text

    # 2. 包装 JS 代码
    wrapped_js = f"""
    function generateCookie() {{
        var document = {{cookie: ""}};
        // ===== 动态 JS 开始 =====
        {raw_js}
        // ===== 动态 JS 结束 =====
        return document.cookie;
    }}
    """

    # 3. 用 execjs 执行
    ctx = execjs.compile(wrapped_js)
    cookie_str = ctx.call("generateCookie")  # 例如: "yunnxun_xxx=...;path=/"
    print(cookie_str)
    # 4. 解析 cookie 字符串为字典（去掉 path 之类属性）
    #    常见的 cookie 格式: "key=value; path=/; domain=..."
    #    这里只取第一对 key=value
    cookie_dict = {}
    if cookie_str:
        # 按分号分割，取第一段
        parts = cookie_str.split(";")
        main_part = parts[0]  # "key=value"
        if "=" in main_part:
            key, value = main_part.split("=", 1)
            cookie_dict[key.strip()] = value.strip()

    print("生成的 cookie:", cookie_dict)
    cookies_tmp.update(cookie_dict)
    print(cookies_tmp)
    return cookies_tmp


url = "https://match.yuanrenxue.com/api/question/13"
headers = {"User-Agent": 'yuanrenxue'}
prices = []
params = {"page": 5,"pageSize":10,"kw":''}
cookies = get_cookie()
res = requests.get(url, cookies=cookies,headers=headers,params=params,verify=False)
print(res.status_code)
print(res.text)
for k in res.json()["data"]:
    prices.append(k)
# for i in range(5):
#     params = {"page": i + 1,"pageSize":10,"kw":''}
#     cookies = get_cookie()
#     if i == 4:
#         res = requests.get(url, cookies=cookies,headers=headers,params=params,verify=False)
#         for k in res.json()["data"]:
#             prices.append(k)
#     else:
#        res=requests.get(url, cookies=cookies,params=params,verify=False)
#        print(res.text)
#        for k in res.json()["data"]:
#            prices.append(k)
print(prices)
result = sum(prices)
print(result)

'''
先请求https://match.yuanrenxue.cn/api2/13  拿到cookie
[910192, 608031, 676968, 620721, 519959, 294834, 455355, 792538, 678646, 904291]
6461535

'''