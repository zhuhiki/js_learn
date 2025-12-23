
import subprocess
import requests


# 执行 Node.js 进程并运行 JavaScript 文件


cookies = {
    "sessionid": "3qpytqhpjpq2yy5zvc9xat0t8ngvob1u",
    "qpfccr": "true",
    "no-alert3": "true",
    "tk": "7604369202606275472"
}
import execjs
import time
import sys
import requests

with open("猿人学第一题.js", "r",encoding='utf-8') as f:
    js = f.read()

def get_m():
    timestamp = int(time.time()) * 1000 + 100000000
    jsobject = execjs.compile(js)
    m1 = jsobject.call("hex_md5", "%d" % timestamp) + "丨" + "%d" % (timestamp / 1000)
    m2=jsobject.call("xx")
    m3=jsobject.call("x1")
    print(m1,m2,m3)
    return m3
'''特别注意丨不是符号|而是汉字丨'''
#
#
url = "https://match.yuanrenxue.com/api/match/1"
# headers = {"User-Agent": "yuanrenxue.project"}
prices = []
for i in range(5):
    params = { "page": i+1,"m": get_m()}
    res = requests.get(url, params=params,cookies=cookies)
    print(res.text)

    for k in res.json()["data"]:
        prices.append(k["value"])

result = sum(prices)/len(prices)
print(result)