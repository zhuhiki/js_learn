# -*- coding: utf-8 -*-
"""
get_page.py —— 一键绕过宝塔WAF(btwaf)滑块, 获取目标页面正确响应
站点: www.alighting.cn

对外接口:
    resp = get(url)   # url 为完整链接或路径, 返回 requests.Response 对象

依赖: requests, Node.js
"""
import os, re, json, subprocess
import requests

HOST = "www.alighting.cn"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:153.0) "
      "Gecko/20100101 Firefox/153.0")
HERE = os.path.dirname(os.path.abspath(__file__))
NODE_SCRIPT = os.path.join(HERE, "waf_token.js")
MAX_ROUNDS = 8

# 全局 Session 持久化 cookies
session = requests.Session()


def http_get(path):
    """
    使用全局 Session 发起 GET 请求，返回 requests.Response 对象。
    即使状态码为 403 也能正常返回响应体。
    自动设置响应编码为 UTF-8，防止中文乱码。
    """
    url = "https://%s%s" % (HOST, path)
    headers = {
        "User-Agent": UA,
        "Referer": "https://%s/" % HOST,
        "Accept-Encoding": "gzip"
    }
    resp = session.get(url, headers=headers, timeout=20)
    # 修复中文乱码：显式指定 UTF-8 编码（该网站为 UTF-8）
    resp.encoding = 'utf-8'
    return resp


def cookies_str():
    """返回当前 Session 中的 Cookie 字符串"""
    return "; ".join("%s=%s" % (c.name, c.value) for c in session.cookies)


def is_slider(html):
    return bool(re.search(r"huadong_[0-9a-f_]+\.js|yanzheng_huadong", html))


def is_cookie_challenge(html):
    return (len(html) < 600) and ("location.href" in html) and not is_slider(html)


def parse_slider(blocked_html):
    """从滑块页抓取 huadong 脚本，解析 type/bt_key/bt_value + 验证路径"""
    m = re.search(r"huadong_[0-9a-f_]+\.js(\?id=\d+)?", blocked_html)
    if not m:
        raise RuntimeError("滑块页里没找到 huadong_*.js 引用")
    resp = http_get("/" + m.group(0))
    js = resp.text
    bt_key = re.search(r'var\s+bt_key\s*=\s*"([0-9a-f]{32})"', js)
    bt_value = re.search(r'var\s+bt_value\s*=\s*"([0-9a-f]{32})"', js)
    typ = re.search(r'yanzheng_huadong\.php\?type=([0-9a-f]{32})', js)
    verify = re.search(r'(/?[0-9a-f_]+_yanzheng_huadong\.php)', js)
    if not (bt_key and bt_value and typ and verify):
        raise RuntimeError("滑块脚本常量解析失败")
    vp = verify.group(1)
    if not vp.startswith("/"):
        vp = "/" + vp
    return {"type": typ.group(1), "bt_key": bt_key.group(1),
            "bt_value": bt_value.group(1), "verify_path": vp}


def calc_value_via_node(bt_value, node="node"):
    """调用 Node 脚本计算 value"""
    proc = subprocess.run([node, NODE_SCRIPT, bt_value],
                          cwd=HERE, capture_output=True, text=True,
                          encoding="utf-8")
    out = (proc.stdout or "").strip()
    if not out:
        raise RuntimeError("Node 无输出; stderr=" + (proc.stderr or "")[:400])
    data = json.loads(out)
    if not data.get("ok"):
        raise RuntimeError("Node 计算失败: " + str(data.get("error")))
    return data["value"]


def solve_slider(html):
    """处理滑块页: 计算 value -> 请求验证 php 换取 httpOnly 通行 cookie"""
    c = parse_slider(html)
    value = calc_value_via_node(c["bt_value"])
    vpath = "%s?type=%s&key=%s&value=%s" % (
        c["verify_path"], c["type"], c["bt_key"], value)
    resp = http_get(vpath)  # Set-Cookie 自动存入 Session
    print("    [滑块] type=%s key=%s" % (c["type"], c["bt_key"]))
    print("    [滑块] bt_value=%s value=%s" % (c["bt_value"], value))
    print("    [滑块] 验证 php status=%s resp=%r" % (resp.status_code, resp.text.strip()[:48]))


def get(url):
    """
    核心函数：自动绕过 WAF，返回最终的 requests.Response 对象。

    :param url: 目标 URL，例如 "https://www.alighting.cn/news/" 或 "/news/"
    :return: requests.Response 对象
    """
    # 从完整 URL 中提取路径
    path = re.sub(r"^https?://[^/]+", "", url)
    if not path:
        path = "/"

    for i in range(MAX_ROUNDS):
        resp = http_get(path)
        html = resp.text
        tag = ("cookie挑战" if is_cookie_challenge(html)
               else "滑块页" if is_slider(html) else "正常")
        print("  [round %d] status=%s len=%d 形态=%s cookies=[%s]" %
              (i, resp.status_code, len(html), tag, cookies_str()))
        if tag == "正常" and resp.status_code == 200:
            return resp
        if tag == "滑块页":
            solve_slider(html)
            continue
        if tag == "cookie挑战":
            continue
        # 其他情况也继续尝试
    # 循环结束仍未成功，返回最后一次的响应
    return resp


def calc_value_via_node(bt_value, node="node"):
    proc = subprocess.run([node, NODE_SCRIPT, bt_value],
                          cwd=HERE, capture_output=True, text=True,
                          encoding="utf-8")
    out = (proc.stdout or "").strip()
    if not out:
        raise RuntimeError("Node 无输出; stderr=" + (proc.stderr or "")[:400])
    data = json.loads(out)
    if not data.get("ok"):
        raise RuntimeError("Node 计算失败: " + str(data.get("error")))
    return data["value"]

print(calc_value_via_node("389568c894563e7e475b1f3d47117e62", node="node"))