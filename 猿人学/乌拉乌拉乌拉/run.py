
import execjs
import requests
import re


headers = {
    "accept": "application/json, text/javascript, */*; q=0.01",
    "accept-language": "zh-CN,zh;q=0.9,zh-TW;q=0.8",
    "cache-control": "no-cache",
    "pragma": "no-cache",
    "priority": "u=1, i",
    "referer": "https://match.yuanrenxue.cn/match/19",
    "sec-ch-ua": "\"Google Chrome\";v=\"147\", \"Not.A/Brand\";v=\"8\", \"Chromium\";v=\"147\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "\"Windows\"",
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-origin",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36",
    "x-requested-with": "XMLHttpRequest"
}
cookies = {
    "HMACCOUNT": "A35B15993DAC6AD7",
    "Hm_lvt_434c501fe98c1a8ec74b813751d4e3e3": "1775452768",
    "Hm_lpvt_434c501fe98c1a8ec74b813751d4e3e3": "1775452768",
    "m": "2c6453d8c7e504c706fc98c30d666f2b|1776582123292",
    "yuanrenxue_cookie": "1778313654|2Im6Vjae8H6YyVHYXk73TBWv5lOxDNJfQaL1QvZVhuuDzFB8aZuhr9TAYtM0TI85nsFvY6fZJJkxoLT8JG0ryMH",
    "Hm_lvt_f80b2b389f44bbfb3bfe1704817d44e0": "1778486864",
    "sessionid": "7fhsety7l91bkayz8fnk7n2uz7g59c96",
    "Hm_lpvt_f80b2b389f44bbfb3bfe1704817d44e0": "1778687632"
}
url = "https://match.yuanrenxue.cn/api/question/19"
prices=[]
for i in range(5):
    params = {"page": i + 1,"pageSize":10,"kw":''}

    if i == 4:
        headers = {"User-Agent": 'yuanrenxue'}
        res = requests.get(url, cookies=cookies,headers=headers,params=params)
        for k in res.json()["data"]:
            prices.append(k)
    else:
       res=requests.get(url, cookies=cookies,params=params)

       for k in res.json()["data"]:
           prices.append(k)
print(prices)
result = sum(prices)
print(result)

'''
直接访问，无反爬

'''