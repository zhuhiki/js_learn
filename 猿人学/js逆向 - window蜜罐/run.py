import execjs
import time
import sys
import requests

with open("resource.js", "r",encoding='utf-8') as f:
    js = f.read()

def get_m():
    jsobject = execjs.compile(js)
    m = jsobject.call("get_m")
    print(m)
    return m
'''特别注意丨不是符号|而是汉字丨'''
#
#

url = "https://match.yuanrenxue.cn/api/question/16"
headers = {"User-Agent": 'yuanrenxue'}
prices = []

cookies={"sessionid": "09zwiuj56bn8ge7lq0npiq2ko3d6ogco"}
for i in range(5):
    m=get_m()["m"]
    t=get_m()["p_s"]
    print(m,t)
    params = {"page": i + 1,"pageSize":10,"kw":'',"m":m,"t":t}

    if i == 4:
        res = requests.get(url, cookies=cookies,headers=headers,params=params)
        for k in res.json()["data"]:
            prices.append(k)
    else:
       res=requests.get(url, cookies=cookies,params=params)
       print(res.text)
       for k in res.json()["data"]:
           prices.append(k)
print(prices)
result = sum(prices)
print(result)

'''
有点难
前面正常代码，扣出btoa(e)函数来，然后第一个问题是像_0x4c28这种明文要在控制台打印输出的为准在源代码中明文给出的顺序不对

然后正常扣完发现window没有定义，写上window={}也没有用，搜索window，发现在代码中有delete window，在浏览器中这段代码执行不了但是在nodejs中能执行，删掉即可

扣完window.md5后发现能够正常获取的token但是访问页面时发现不对，此时要注意是window蜜罐，可能导致我们走错了加密的路径。

重点看可能导致分歧的代码，发现有三目运算符的，还有trycatch语句。跟浏览器进行比对，发现n.g在本地未定义,在浏览器是个window，我们赋值为true即可。
'''
