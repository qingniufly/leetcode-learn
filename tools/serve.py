#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
本地预览服务器：python3 tools/serve.py [端口]（默认 8000，从 docs/ 起服务）。

为什么不用裸的 `python3 -m http.server`：
    它只发 Last-Modified、不发 Cache-Control，浏览器会按「启发式缓存」
    在一段时间内**不回源校验**直接用旧 HTML。页面是生成物，重新构建后
    用户浏览器里可能还是旧 payload（表现为动画/高亮和最新代码对不上）。
    这里给 HTML 加 `Cache-Control: no-cache`：每次都回源校验，
    内容没变走 304 不重传，变了立刻拿到新页面。静态资源仍带 ?v= 版本号。
"""

import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class NoCacheHTMLHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        # 只针对 HTML 禁启发式缓存；css/js 靠 URL 里的 ?v= 内容哈希失效
        if self.path.split("?")[0].endswith((".html", "/")):
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()


def main() -> None:
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    handler = partial(NoCacheHTMLHandler, directory=str(ROOT / "docs"))
    # 显式绑 IPv4：避免和只占 IPv6 的进程「同端口共存」导致浏览器命中别的服务
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    print("预览: http://127.0.0.1:%d/  (服务目录 %s)" % (port, ROOT / "docs"))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()