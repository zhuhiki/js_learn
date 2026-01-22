
import subprocess
import requests


# 执行 Node.js 进程并运行 JavaScript 文件



import execjs
import time
import sys
import requests

with open("cookie_code.js", "r",encoding='utf-8') as f:
    js = f.read()

def get_m():
    jsobject = execjs.compile(js)
    m = jsobject.call("get_m")
    print(m)
    return m
'''特别注意丨不是符号|而是汉字丨'''
#
#
url = "https://match.yuanrenxue.com/api/match/2"
# headers = {"User-Agent": "yuanrenxue.project"}

prices = []
for i in range(5):
    params = {"page": i + 1}
    cookies = {
         "tk": "-3107777353445494401",
    "sessionid": "ip2ku5kkbzkiu2j337u2h3bywvqn7c1z",
        "m": get_m()
    }
    res = requests.get(url, params=params, cookies=cookies)
    print(res.text)

    for k in res.json()["data"]:
        prices.append(k["value"])
print(prices)
result = sum(prices)
print(result)

'''动态cookie
在页面事件监听中打上脚本断点
再先用hook cookie的生成位置。
Object.defineProperty(document,'cookie',{
set:function(val){
debugger;
return val;
}
})
找到位置后进行反混淆
然后依次补代码。
'''

