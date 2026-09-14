# -*- coding: utf-8 -*-
"""
get_page.py —— 一键绕过宝塔WAF(btwaf)滑块, 拿目标页面正确 HTML
站点: www.alighting.cn

宝塔WAF 有多道门, 且同一 IP 返回形态会变化, 本脚本用一个持久 CookieJar
+ 循环统一兜住三种形态:

  形态A  cookie挑战 : 403 + 极短 body + Set-Cookie(6f52...=xxx) + JS重定向
                     -> CookieJar 自动存下该 cookie, 带上重试。
  形态B  滑块验证页 : 200/403 且含 huadong_*.js
                     -> 抓脚本常量算 value -> 请求验证 php 拿 httpOnly 通行 cookie
                        (fa36...=xxx) -> CookieJar 存下, 带上重试。
  形态C  正常页面   : 完成, 输出/保存 HTML。

所有 HTTP 都由 Python 发出(链路一致); Node(waf_token.js) 只做纯计算:
  value = MD5(transform(bt_value)),  transform=每字符 charCode+1 拼接。

依赖: 系统 Node.js; Python 仅标准库。
用法:
  python get_page.py                    # 默认 /news/
  python get_page.py /news/             # 指定路径
  python get_page.py /news/  out.html   # 抓并保存
"""
import sys, os, json, subprocess, gzip, io, re
import urllib.request, urllib.error, http.cookiejar

HOST = "www.alighting.cn"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:153.0) "
      "Gecko/20100101 Firefox/153.0")
HERE = os.path.dirname(os.path.abspath(__file__))
NODE_SCRIPT = os.path.join(HERE, "waf_token.js")
MAX_ROUNDS = 8

_cj = http.cookiejar.CookieJar()
_opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(_cj))


def http_get(path):
    """GET(带持久 CookieJar), 返回 (status, html, headers)。403 也能读 body。"""
    url = "https://%s%s" % (HOST, path)
    headers = {"User-Agent": UA,
               "Referer": "https://%s/" % HOST,
               "Accept-Encoding": "gzip"}
    req = urllib.request.Request(url, headers=headers)
    try:
        r = _opener.open(req, timeout=20)
        status, raw, h = r.status, r.read(), r.headers
    except urllib.error.HTTPError as e:
        status, raw, h = e.code, e.read(), e.headers
    if h.get("Content-Encoding") == "gzip":
        raw = gzip.GzipFile(fileobj=io.BytesIO(raw)).read()
    return status, raw.decode("utf-8", "replace"), h


def cookies_str():
    return "; ".join("%s=%s" % (c.name, c.value) for c in _cj)


def is_slider(html):
    return bool(re.search(r"huadong_[0-9a-f_]+\.js|yanzheng_huadong", html))


def is_cookie_challenge(html):
    # WAF cookie 挑战: body 极短(几百字节) + JS 重定向, 且不是滑块页、不是正常页。
    # 真页面也可能含 location.href, 所以必须叠加"body 很短"这个硬特征。
    return (len(html) < 600) and ("location.href" in html) and not is_slider(html)


def parse_slider(blocked_html):
    """从滑块页抓 huadong 脚本, 解析 type/bt_key/bt_value + 验证路径。"""
    m = re.search(r"huadong_[0-9a-f_]+\.js(\?id=\d+)?", blocked_html)
    if not m:
        raise RuntimeError("滑块页里没找到 huadong_*.js 引用")
    _st, js, _h = http_get("/" + m.group(0))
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
    """处理滑块页: 算 value -> 请求验证 php 换 httpOnly 通行 cookie。"""
    c = parse_slider(html)
    value = calc_value_via_node(c["bt_value"])
    vpath = "%s?type=%s&key=%s&value=%s" % (
        c["verify_path"], c["type"], c["bt_key"], value)
    st, body, h = http_get(vpath)   # Set-Cookie 会自动进 CookieJar
    print("    [滑块] type=%s key=%s" % (c["type"], c["bt_key"]))
    print("    [滑块] bt_value=%s value=%s" % (c["bt_value"], value))
    print("    [滑块] 验证 php status=%s resp=%r" % (st, body.strip()[:48]))


def fetch(path):
    """核心: 循环兜住多道门, 返回 (status, html)。"""
    for i in range(MAX_ROUNDS):
        st, html, _ = http_get(path)
        tag = ("cookie挑战" if is_cookie_challenge(html)
               else "滑块页" if is_slider(html) else "正常")
        print("  [round %d] status=%s len=%d 形态=%s cookies=[%s]" %
              (i, st, len(html), tag, cookies_str()))
        if tag == "正常" and st == 200:
            return st, html
        if tag == "滑块页":
            solve_slider(html)
            continue   # 换到 httpOnly cookie 后重试
        if tag == "cookie挑战":
            continue   # cookie 已进 CookieJar, 直接重试
        # 其它(如 200 但异常) 也再试一轮
    return st, html


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "/news/"
    save_to = sys.argv[2] if len(sys.argv) > 2 else None

    print("[*] 目标: https://%s%s" % (HOST, path))
    status, html = fetch(path)

    m = re.search(r"<title>([^<]*)</title>", html)
    title = m.group(1) if m else ""
    print("[=] status=%s len=%d title=%s" % (status, len(html), title))
    if is_slider(html) or is_cookie_challenge(html):
        print("XXX 仍被拦截, 未拿到正确 HTML")
    else:
        print("*** 成功, 拿到正确 HTML ***")
    print("[=] 最终 cookies: %s" % cookies_str())

    if save_to:
        with open(save_to, "w", encoding="utf-8") as f:
            f.write(html)
        print("[=] HTML 已保存到:", save_to)
    return html


if __name__ == "__main__":
    main()
