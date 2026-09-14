#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from typing import Optional
from urllib.parse import urlparse

import requests as plain_requests
from curl_cffi import requests
from lxml import etree

PROXY_API = "https://proxy-rest-us.wisersone.com/proxy/hk_wisers"
DEFAULT_URL = "https://www.mtbr.com/whats-new/posts/6157309"
BROWSER_IMPERSONATE = "firefox147"
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:147.0) "
    "Gecko/20100101 Firefox/147.0"
)
CHALLENGE_RE = re.compile(r"window\.POW_CHALLENGE_DATA\s*=\s*\{(.*?)\}\s*;", re.S)
FIELD_RE = re.compile(r"([a-zA-Z_]+)\s*:\s*['\"]([^'\"]*)['\"]")
TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.I | re.S)


def get_proxy(timeout: float = 8) -> dict[str, str]:
    response = plain_requests.get(PROXY_API, timeout=timeout)
    response.raise_for_status()
    payload = response.json()
    proxy = payload.get("proxy")
    if not proxy:
        raise RuntimeError(f"proxy API did not return a proxy: {payload}")
    return {"http": proxy, "https": proxy}


def parse_challenge(html: str) -> Optional[dict[str, str]]:
    match = CHALLENGE_RE.search(html)
    if not match:
        return None
    data = dict(FIELD_RE.findall(match.group(1)))
    required = {"challenge_nonce", "challenge_hmac", "difficulty", "difficulty_char", "issued_at"}
    missing = required.difference(data)
    if missing:
        raise RuntimeError(f"PoW challenge is missing fields: {sorted(missing)}")
    return data


def solve_challenge(data: dict[str, str]) -> tuple[int, str]:
    prefix = data["difficulty_char"] * int(data["difficulty"])
    base = (data["challenge_nonce"] + data["issued_at"]).encode("ascii")
    for counter in range(1, 10_000_001):
        digest = hashlib.sha256(base + str(counter).encode("ascii")).hexdigest()
        if digest.startswith(prefix):
            return counter, digest
    raise RuntimeError("PoW solution not found before the server's 10,000,000 limit")


def page_title(html: str) -> str:
    match = TITLE_RE.search(html)
    return re.sub(r"\s+", " ", match.group(1)).strip() if match else ""


def fetch(url: str, *, use_proxy: bool = True, timeout: float = 30, attempts: int = 4):
    last_error: Optional[Exception] = None

    for attempt in range(1, attempts + 1):
        proxy_config = get_proxy() if use_proxy else None
        proxy = proxy_config["https"] if proxy_config else None
        session = requests.Session(impersonate=BROWSER_IMPERSONATE, proxies=proxy_config)
        session.headers.update(
            {
                "User-Agent": USER_AGENT,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.5",
                "Upgrade-Insecure-Requests": "1",
                "Sec-Fetch-Dest": "document",
                "Sec-Fetch-Mode": "navigate",
                "Sec-Fetch-Site": "none",
                "Sec-Fetch-User": "?1",
                "Priority": "u=0, i",
            }
        )

        try:
            response = session.get(url, timeout=timeout, allow_redirects=True)
            challenge = parse_challenge(response.text)
            counter = None
            digest = None
            cookies = session.cookies.get_dict()
            bot_flag = cookies.get("xf_is_suspected_bot")
            client_ip = cookies.get("xf_client_ip")

            # The site now rejects stale TLS/browser fingerprints with a 406
            # after PoW. Rotate immediately instead of spending time solving it.
            if challenge and bot_flag == "1":
                raise RuntimeError(
                    f"proxy/browser fingerprint was marked as a bot "
                    f"(proxy={proxy}, clientIp={client_ip})"
                )

            if challenge:
                counter, digest = solve_challenge(challenge)
                cookie_value = "|".join(
                    (
                        challenge["challenge_nonce"],
                        challenge["issued_at"],
                        str(counter),
                        digest,
                        challenge["challenge_hmac"],
                    )
                )
                domain = challenge.get("cookie_domain") or urlparse(url).hostname
                session.cookies.set(
                    "pow_bypass",
                    cookie_value,
                    domain=domain,
                    path="/",
                    secure=True,
                )
                response = session.get(
                    url,
                    timeout=timeout,
                    allow_redirects=True,
                    headers={"Referer": url, "Sec-Fetch-Site": "same-origin"},
                )

            remaining = parse_challenge(response.text)
            valid = (
                response.status_code == 200
                and remaining is None
                and "<html" in response.text[:2000].lower()
                and len(response.content) > 10_000
            )
            meta = {
                "success": valid,
                "attempt": attempt,
                "proxy": proxy,
                "status": response.status_code,
                "finalUrl": response.url,
                "contentType": response.headers.get("content-type"),
                "length": len(response.content),
                "title": page_title(response.text),
                "impersonate": BROWSER_IMPERSONATE,
                "clientIp": client_ip,
                "suspectedBot": bot_flag,
                "powSolved": challenge is not None,
                "powCounter": counter,
                "powDigest": digest,
                "challengeRemaining": remaining is not None,
            }
            if valid:
                return response, meta
            last_error = RuntimeError(f"HTML validation failed: {json.dumps(meta)}")
        except Exception as exc:
            last_error = exc

        if attempt < attempts:
            time.sleep(min(attempt, 3))

    raise RuntimeError(f"failed after {attempts} attempts: {last_error}") from last_error


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", nargs="?", default=DEFAULT_URL)
    parser.add_argument("-o", "--output", default="out/mtbr_page.html")
    parser.add_argument("--direct", action="store_true", help="do not use the proxy API")
    parser.add_argument("--timeout", type=float, default=30)
    parser.add_argument("--attempts", type=int, default=4)
    args = parser.parse_args()

    try:
        response, meta = fetch(
            args.url,
            use_proxy=not args.direct,
            timeout=args.timeout,
            attempts=args.attempts,
        )
        print(response.text)
        print(json.dumps(meta, ensure_ascii=False, indent=2))
        html=etree.HTML(response.text)
        url_list=html.xpath('''//h3[@class="structItem-title"]/a[1]/@href''')
        for article_url in url_list:

            post_id = re.search('\.(\d+)', article_url).group(1)
            print(f"post_id: {post_id}")

        return 0
    except Exception as exc:
        print(json.dumps({"success": False, "error": str(exc)}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

