#!/usr/bin/env python3
"""Optional browser check for the /embed frame policies.
可选的浏览器校验：`/embed` 的 frame 策略到底拦没拦住。

`tests/verify.py` 只能断言响应头在不在；文档会不会被浏览器提交、`<meta
name="referrer">` 有没有真的改变子请求的 Referer，只有真实浏览器能判。本工具用
Playwright 驱动本机 Chromium（或 Edge），自建实例跑一遍，失败返回非 0。

它不在 CI 里，也不进 `scripts/check-fast.sh`：核心门禁保持零依赖纯 HTTP。
决策见 `.agents/adr/0003-browser-frame-check-as-optional-tool.md`。

用法:
    python tools/frame_check.py                    # 本机 Chromium，自建实例
    python tools/frame_check.py --channel msedge   # 用系统 Edge
    python tools/frame_check.py --headed --slow 2  # 看着它跑，每个用例等 2 秒

准备浏览器（一次性）:
    pip install playwright
    python -m playwright install chromium
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import threading
import urllib.error
import urllib.request
from importlib.metadata import PackageNotFoundError, version

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from hls_test import app  # noqa: E402

# 跨源靠两个 host 名指向同一实例：服务只监听 127.0.0.1，父页用 localhost。
CHILD_HOST = "127.0.0.1"
PARENT_HOST = "localhost"

ADD_FRAME = """(src) => {
  document.querySelectorAll('iframe.probe').forEach((f) => f.remove());
  const f = document.createElement('iframe');
  f.className = 'probe';
  f.src = src;
  f.width = 480;
  f.height = 240;
  document.body.appendChild(f);
}"""


def build_cases(parent: str, child: str) -> list[tuple[str, str, str, bool]]:
    """(标签, 父页 URL, iframe src, 期望是否加载)。"""
    return [
        ("cross-origin | frame=none", parent,
         child + "/embed?frame=none", True),
        ("cross-origin | frame=deny", parent,
         child + "/embed?frame=deny", False),
        ("cross-origin | frame=sameorigin", parent,
         child + "/embed?frame=sameorigin", False),
        ("cross-origin | frame=csp-self", parent,
         child + "/embed?frame=csp-self", False),
        ("cross-origin | csp-allow=other site", parent,
         child + "/embed?frame=csp-allow&allow=https://portal.example.com",
         False),
        ("cross-origin | csp-allow=parent origin", parent,
         child + "/embed?frame=csp-allow&allow=" + parent, True),
        ("same-origin  | frame=sameorigin", child,
         child + "/embed?frame=sameorigin", True),
        ("same-origin  | frame=csp-self", child,
         child + "/embed?frame=csp-self", True),
        ("same-origin  | csp-allow=other site", child,
         child + "/embed?frame=csp-allow&allow=https://portal.example.com",
         False),
    ]


class Server(threading.Thread):
    """把 app.make_server 包成后台线程；port=0 由系统分配。"""

    def __init__(self, port: int):
        super().__init__(daemon=True)
        self.httpd = app.make_server(CHILD_HOST, port)
        self.port = self.httpd.server_address[1]

    def run(self) -> None:
        self.httpd.serve_forever()

    def stop(self) -> None:
        self.httpd.shutdown()


def reachable(url: str) -> bool:
    try:
        with urllib.request.urlopen(url, timeout=5):
            return True
    except (urllib.error.URLError, OSError):
        return False


def probe(browser, parent_url: str, src: str, wait_ms: int):
    """在 iframe 里加载 src，返回 (控制台错误, 子页面发出的列表请求)。"""
    ctx = browser.new_context()
    page = ctx.new_page()
    errors: list[str] = []
    hits: list[tuple[str, str | None]] = []
    page.on("console",
            lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("request",
            lambda r: hits.append((r.url, r.headers.get("referer")))
            if "/hls/embed/playlist.m3u8" in r.url else None)
    page.goto(parent_url, wait_until="load")
    page.evaluate(ADD_FRAME, src)
    page.wait_for_timeout(wait_ms)
    ctx.close()
    return errors, hits


def referrer_matrix(browser, parent: str, child: str, wait_ms: int):
    """?ref= 必须改变子页面自己拉列表时发的 Referer。"""
    out = []
    for ref in ("no-referrer", "origin", "origin-when-cross-origin",
                "strict-origin-when-cross-origin"):
        _, hits = probe(browser, parent,
                        f"{child}/embed?frame=none&ref={ref}", wait_ms)
        out.append((ref, hits[0][1] if hits else "FRAME BLOCKED"))
    return out


def framed_document_headers(browser, child: str, wait_ms: int) -> dict:
    """同源 iframe 才能读子文档，问它收到了什么请求头。"""
    ctx = browser.new_context()
    page = ctx.new_page()
    page.goto(child + "/", wait_until="load")
    page.evaluate(ADD_FRAME, child + "/embed/echo")
    page.wait_for_timeout(wait_ms)
    txt = page.evaluate(
        "() => document.querySelector('iframe.probe')"
        ".contentDocument.body.innerText")
    ctx.close()
    return json.loads(txt)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=0, help="监听端口，默认随机")
    ap.add_argument("--channel", default=None,
                    help="浏览器通道，如 msedge；默认用 Playwright 自带的 chromium")
    ap.add_argument("--headed", action="store_true", help="显示浏览器窗口")
    ap.add_argument("--slow", type=float, default=1.2,
                    help="每个用例等待秒数，默认 1.2")
    args = ap.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("缺少 Playwright：\n"
              "  pip install playwright\n"
              "  python -m playwright install chromium", file=sys.stderr)
        return 2

    app.init_media(cache_dir=None)
    app.QUIET = True
    server = Server(args.port)
    server.start()
    child = f"http://{CHILD_HOST}:{server.port}"
    parent = f"http://{PARENT_HOST}:{server.port}"
    wait_ms = int(args.slow * 1000)

    try:
        # 跨源前提：localhost 必须能打到只监听 127.0.0.1 的实例。
        if not reachable(parent + "/"):
            print(f"{parent} 打不开。父页与子页必须跨源，而服务只监听 "
                  f"{CHILD_HOST}；请检查 localhost 是否被解析到了 ::1。",
                  file=sys.stderr)
            return 2

        bad = 0
        rows = []
        with sync_playwright() as p:
            browser = (p.chromium.launch(channel=args.channel,
                                         headless=not args.headed))
            for label, page_url, src, should_load in build_cases(parent, child):
                errors, hits = probe(browser, page_url, src, wait_ms)
                loaded = bool(hits)
                refused = any("X-Frame-Options" in e or "frame-ancestors" in e
                              for e in errors)
                # 两个信号必须同时成立：文档没加载，且浏览器给出了拒绝理由。
                good = loaded == should_load and refused != should_load
                bad += 0 if good else 1
                rows.append((good, label, should_load, loaded, refused,
                             errors[0] if errors else ""))
            refs = referrer_matrix(browser, parent, child, wait_ms)
            echo = framed_document_headers(browser, child, wait_ms)
            browser_version = f"{browser.browser_type.name} {browser.version}"
            browser.close()
    finally:
        server.stop()

    print(f"\nbrowser: {browser_version}   {child}  vs  {parent}\n")
    for good, label, want, got, refused, err in rows:
        print(f"{'PASS' if good else 'FAIL'}  {label:42s} "
              f"want={'load' if want else 'block':5s} "
              f"got={'load' if got else 'block':5s} "
              f"refusal_logged={refused}")
        if err:
            print(f"      console: {err[:120]}")

    print("\nReferer sent by the child page's own fetch, by ?ref=")
    for ref, sent in refs:
        print(f"  {ref:34s} -> {sent!r}")

    print("\nHeaders the framed document itself received (/embed/echo)")
    print(json.dumps(echo, indent=2, ensure_ascii=False))

    try:
        print(f"\nplaywright {version('playwright')}", end="")
    except PackageNotFoundError:
        pass
    print(f"; cases: {len(rows)}  failed: {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
