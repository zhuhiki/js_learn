
import execjs
import httpx
import requests
import re

# requests=httpx.Client(http2=True,verify=False)

session = requests.session()
session.headers={}
url = "https://match.yuanrenxue.cn/api/question/3"
session.headers =  {
    "Host": "match.yuanrenxue.cn",
    "Connection": "keep-alive",
    "Pragma": "no-cache",
    "Cache-Control": "no-cache",
    "sec-ch-ua-platform": "\"Windows\"",
    "X-Requested-With": "XMLHttpRequest",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36",
    "Accept": "*/*",
    "sec-ch-ua": "\"Chromium\";v=\"148\", \"Google Chrome\";v=\"148\", \"Not/A)Brand\";v=\"99\"",
    "sec-ch-ua-mobile": "?0",
    "Sec-Fetch-Site": "same-origin",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Dest": "empty",
    "Referer": "https://match.yuanrenxue.cn/match/3",
    "Accept-Encoding": "gzip, deflate, br, zstd",
    "Accept-Language": "zh-CN,zh;q=0.9,zh-TW;q=0.8"
}
prices = []
headers = {"User-Agent": 'yuanrenxue'}
cookies={"sessionid": "ixr3aafpz2jyjp7nol58fidfnanq5otp"}
for i in range(5):
    params = {"page": i + 1,"pageSize":10,"kw":''}

    if i == 4:
        pre_res = session.get('https://match.yuanrenxue.cn/api2/3', cookies=cookies)
        cookies['sessionid'] = pre_res.cookies['sessionid']
        res = session.get(url, params=params,headers=headers)
        for k in res.json()["data"]:
            prices.append(k)
    else:
       # pre_res=requests.get('https://match.yuanrenxue.cn/api2/3',cookies=cookies,headers=headers)
       # print(pre_res)
       # set_cookie_header = pre_res.headers.get("Set-Cookie")
       # print(set_cookie_header)
       pre_res=session.get('https://match.yuanrenxue.cn/api2/3',cookies=cookies)

       cookies['sessionid'] = pre_res.cookies['sessionid']
       print(pre_res)
       res=session.get(url,params=params)

       # res=requests.get(url, cookies=cookies,params=params)
       print(res.text)
       for k in res.json()["data"]:
           prices.append(k)
print(prices)
result = sum(prices)
print(result)

'''
这里需要用到fillder获取真正的请求头，需要先访问https://match.yuanrenxue.cn/api2/3才能获取到数据，所以这里需要用的session来保持会话，这样
才能保证访问顺序的正确性。同时这个接口对请求头的校验非常严格，结合fillder能够正确发起请求，所以这里推测可能是应为检测请求头的数据顺序, 所以在fiddler中找到该接口，复制里面的请求头数据
需要fillder里的请求头顺序，同时headers = headers ，默认会打乱请求头的顺序，所以在定义完session后还需要设置session.headres。


'''