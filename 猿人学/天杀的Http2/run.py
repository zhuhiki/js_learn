
import execjs
import httpx
import re

requests=httpx.Client(http2=True,verify=False)



url = "https://match.yuanrenxue.cn/api/question/17"
headers = {"User-Agent": 'yuanrenxue'}
prices = []

cookies={"sessionid": "ixr3aafpz2jyjp7nol58fidfnanq5otp"}
for i in range(5):
    params = {"page": i + 1,"pageSize":10,"kw":''}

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
直接使用import requests 导入的requests是不支持http2.0的，所以需要使用支持http2.0的库去进行请求，这里使用的是 httpx

httpx.Client 里面写了两个参数，

http2 = True  : 表示开启http2.0

verify= False  :关闭 SSL 证书验证


'''