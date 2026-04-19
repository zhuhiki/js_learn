
import subprocess
import requests


# 执行 Node.js 进程并运行 JavaScript 文件


cookies = {
    "sessionid": "c89dn6a1mw3z0ffqod97969w1sqb5zlo"
}
import execjs
import time
import sys
import requests

with open("resource.js", "r",encoding='utf-8') as f:
    js = f.read()

def get_m():
    timestamp = int(time.time()) * 1000 + 100000000
    jsobject = execjs.compile(js)
    # m1 = jsobject.call("hex_md5", "%d" % timestamp) + "丨" + "%d" % (timestamp / 1000)
    # m2=jsobject.call("xx")
    m3=jsobject.call("x1")
    print(m3)
    return m3
'''特别注意丨不是符号|而是汉字丨'''
#
#
url = "https://match.yuanrenxue.cn/api/question/1"
headers = {"User-Agent": 'yuanrenxue'}
prices = []
for i in range(5):
    params = { "page": i+1,"pageSize":10,"kw":'',"m": get_m()}
    if i==4:
        res = requests.get(url, params=params,cookies=cookies, headers=headers)
    else:
        res = requests.get(url, params=params,cookies=cookies)
    print(res.text)
    for k in res.json()["data"]:
        prices.append(k)

result = sum(prices)
print(result)