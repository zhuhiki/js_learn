

import subprocess
import requests


# 执行 Node.js 进程并运行 JavaScript 文件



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

url = "https://match.yuanrenxue.cn/api/question/15"
headers = {"User-Agent": 'yuanrenxue'}
prices = []

cookies={"sessionid": "kxb7gsb306ovh8scwqj204a2wrb1z5ya"}
for i in range(5):
    params = {"page": i + 1,"pageSize":10,"kw":'',"m":get_m()}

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
简单的跟栈后发现window.q函数存放在wasm的文件中，将wasm下载下来并用下面代码将wasm转换成base64编码
import base64

with open("encode.wasm", "rb") as f:
    b64 = base64.b64encode(f.read()).decode()

print(b64)

逐行解析
1. 变量定义与 Base64 解码
javascript
const binary = atob(wasmBase64);
wasmBase64 是预先定义好的 Base64 字符串，通常直接写在 <script> 标签内，代表整个 .wasm 文件的 Base64 编码。

atob() 是浏览器内置函数，用于解码 Base64 编码的 ASCII 字符串，得到原始的二进制字符串。
结果：binary 是一个字符串，每个字符的 charCode 对应原始 Wasm 文件的一个字节。

2. 将二进制字符串转换为字节数组
javascript
const bytes = new Uint8Array(binary.length);
for (let i = 0; i < binary.length; i++) {
    bytes[i] = binary.charCodeAt(i);
}
Uint8Array 是一个固定长度的 8 位无符号整数数组，用于存储原始的字节数据。

循环遍历 binary 字符串，通过 charCodeAt(i) 获取每个字符的 Unicode 编码（0–255），并赋值给 bytes[i]。

结果：bytes 现在是一个包含原始 Wasm 字节码的 Uint8Array，可以交给 WebAssembly API 使用。

3. 编译与实例化 WebAssembly 模块
javascript
const mod = new WebAssembly.Module(bytes);
const ins = new WebAssembly.Instance(mod);
WebAssembly.Module(bytes) 会将字节码编译为浏览器可执行的模块。这一步是同步的，会验证并编译 Wasm 代码。

new WebAssembly.Instance(mod) 会实例化编译好的模块，返回一个实例对象。这里没有传入任何导入对象（imports），说明该 Wasm 模块不需要外部依赖（比如没有从 env 导入函数或内存）。

结果：ins 是实例，其 exports 属性包含了 Wasm 内部导出的所有函数、全局变量、内存等。

4. 暴露导出函数为全局变量
javascript
window.q = ins.exports.encode || ins.exports.q;
ins.exports 是一个对象，包含了 Wasm 模块中所有 export 的内容。

这里首先尝试获取 ins.exports.encode，如果不存在（名字不同），则退而求其次获取 ins.exports.q。

将该函数赋值给 window.q，使其成为全局函数，其他脚本或控制台就可以直接调用 window.q()。

结果：你在控制台测试的 window.q(a, b) 就是这个 Wasm 函数。


'''