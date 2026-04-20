
import subprocess
import requests


# 执行 Node.js 进程并运行 JavaScript 文件


cookies = {
    "sessionid": "e509fee13wd7btdosg9jkr0xst6vpzim"
}
import execjs
import time
import sys
import requests

with open("resource.js", "r",encoding='utf-8') as f:
    js = f.read()

def get_m(x):
    jsobject = execjs.compile(js)
    m = jsobject.call("get_m",x)
    print(m)
    return m
'''特别注意丨不是符号|而是汉字丨'''
#
#
url = "https://match.yuanrenxue.cn/api/question/12"
headers = {"User-Agent": 'yuanrenxue'}
prices = []
for i in range(5):
    params = { "page": i+1,"pageSize":10,"kw":'',"m": get_m(i+1),}
    if i==4:
        res = requests.get(url, params=params,cookies=cookies, headers=headers)
    else:
        res = requests.get(url, params=params,cookies=cookies)
    print(res.text)
    for k in res.json()["data"]:
        prices.append(k)

result = sum(prices)
print(result)
'''
简单题，从send函数进去一路逆向即可，url中的m是加密。
'''