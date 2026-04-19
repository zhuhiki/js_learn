
import subprocess
import requests


# 执行 Node.js 进程并运行 JavaScript 文件



import execjs
import time
import sys
import requests

with open("cookie_code.js", "r",encoding='utf-8') as f:
    js = f.read()

def get_m(x):
    jsobject = execjs.compile(js)
    m = jsobject.call("get_m",x)
    print(m)
    return m
'''特别注意丨不是符号|而是汉字丨'''
#
#
url = "https://match.yuanrenxue.com/api/question/2"
headers = {"User-Agent": "yuanrenxue"}
prices = []
for i in range(5):
    # time.sleep(5)
    params = {"page": i + 1,"pageSize":10,"kw":''}
    cookies = {
    "sessionid": "e509fee13wd7btdosg9jkr0xst6vpzim",
    "m": get_m(0)
}
    # print(get_m())
    if i == 4:
        res = requests.get(url, params=params, cookies=cookies,headers=headers,verify=False)
        if res.status_code == 202:
            time.sleep(10)
            cookies = {
                "sessionid": "e509fee13wd7btdosg9jkr0xst6vpzim",
                "m": get_m(0)
            }
            res = requests.get(url, params=params, cookies=cookies,headers=headers,verify=False)
            print(res.status_code)
        if res.status_code == 200:
            for k in res.json()["data"]:
                prices.append(k)
    else:
        print(cookies)
        res = requests.get(url, params=params, cookies=cookies,verify=False)
        print("url",res.url)
        # print(res.text)
        print(res.status_code)
        if res.status_code == 202:
            time.sleep(5)
            cookies = {
                "sessionid": "e509fee13wd7btdosg9jkr0xst6vpzim",
                "m": get_m(0)
            }
            res = requests.get(url, params=params, cookies=cookies, verify=False)
            print(res.status_code)
        if res.status_code == 200:
            print(res.json())
            for k in res.json()["data"]:
                prices.append(k)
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

遇到202的问题，难以解决，动态cookie的m解析正确，碰运气把第五页成功请求了，很奇怪的网站
'''

'''[251522, 271124, 637388, 380931, 628876, 731685, 162474, 849242, 340679, 790069],
[606317, 985746, 837219, 982755, 480577, 733599, 545571, 909688, 209997, 343079],
[
        108363,
        725698,
        664828,
        132627,
        348909,
        755411,
        108635,
        437438,
        110034,
        762412
    ],
    [
        652455,
        575468,
        681854,
        955359,
        171124,
        787181,
        339957,
        163546,
        380356,
        228798
    ]
[472317, 282032, 219677, 837687, 856904, 109275, 371063, 419594, 317218, 744591]

25399349
'''