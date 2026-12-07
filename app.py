#!/usr/bin/env python3
"""部署验证服务：零依赖 WSGI 应用，可同时跑在 Vercel 和 Render 上。

提供:
  GET /         首页，显示运行状态
  GET /health   健康检查（用于探活）
  GET /api/info 返回运行时信息

Vercel: 根目录 app.py 定义顶层 app（WSGI callable），Vercel 自动识别并
        把所有请求路由到这里，无需 Start Command、无需 PORT。
Render: python3 app.py 由 wsgiref 起服务，读取 PORT 环境变量。
本地:   python3 app.py，默认 8000 端口。
"""
import json
import os
import platform
import sys
from datetime import datetime, timezone
from wsgiref.simple_server import make_server

START = datetime.now(timezone.utc)


def runtime_info():
    return {
        "status": "ok",
        "service": "render-demo",
        "started_at": START.isoformat(),
        "uptime_seconds": int((datetime.now(timezone.utc) - START).total_seconds()),
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "region": os.environ.get(
            "VERCEL_REGION", os.environ.get("RENDER_REGION", "unknown")
        ),
        "hostname": os.environ.get(
            "VERCEL_URL", os.environ.get("RENDER_INSTANCE_ID", "unknown")
        ),
        "vercel": bool(os.environ.get("VERCEL")),
        "render": bool(os.environ.get("RENDER")),
    }


INDEX = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>部署链路验证</title>
<style>
 body{{margin:0;min-height:100vh;display:grid;place-items:center;
   font:16px/1.6 -apple-system,BlinkMacSystemFont,"PingFang SC",sans-serif;
   background:#0b0e14;color:#e6edf3}}
 .card{{max-width:560px;padding:40px;border:1px solid #21262d;border-radius:16px;
   background:#11161d;box-shadow:0 8px 40px rgba(0,0,0,.5)}}
 h1{{margin:0 0 8px;font-size:24px}}
 .ok{{display:inline-block;padding:3px 10px;border-radius:99px;font-size:13px;
   background:#0d2f1d;color:#3fb950;border:1px solid #238636}}
 dl{{display:grid;grid-template-columns:auto 1fr;gap:8px 20px;margin:24px 0 0;
   font-size:14px}}
 dt{{color:#8b949e}} dd{{margin:0;color:#e6edf3;word-break:break-all}}
 code{{background:#161b22;padding:2px 6px;border-radius:5px;font-size:13px}}
</style></head><body>
<div class="card">
  <h1>部署链路验证 <span class="ok">运行中</span></h1>
  <p style="color:#8b949e;margin:0">零依赖 Python 服务 · 已成功启动</p>
  <dl>
    <dt>Python</dt><dd>{python}</dd>
    <dt>区域</dt><dd>{region}</dd>
    <dt>平台</dt><dd>{platform_name}</dd>
    <dt>已运行</dt><dd>{uptime} 秒</dd>
    <dt>接口</dt><dd><code>/health</code> <code>/api/info</code></dd>
  </dl>
</div></body></html>
"""

JSON_TYPE = "application/json; charset=utf-8"
HTML_TYPE = "text/html; charset=utf-8"


def app(environ, start_response):
    """WSGI 入口：Vercel 会识别并调用它处理所有请求。"""
    path = environ.get("PATH_INFO", "/") or "/"
    method = environ.get("REQUEST_METHOD", "GET").upper()

    def respond(status, body, content_type):
        raw = body.encode("utf-8") if isinstance(body, str) else body
        start_response(
            status,
            [("Content-Type", content_type), ("Content-Length", str(len(raw)))],
        )
        return [raw]

    if method not in ("GET", "HEAD"):
        return respond(
            "405 Method Not Allowed",
            json.dumps({"error": "method not allowed"}),
            JSON_TYPE,
        )

    if path == "/":
        info = runtime_info()
        platform_name = "Vercel" if info["vercel"] else (
            "Render" if info["render"] else "本地"
        )
        html = INDEX.format(
            python=info["python"],
            region=info["region"],
            platform_name=platform_name,
            uptime=info["uptime_seconds"],
        )
        return respond("200 OK", html, HTML_TYPE)

    if path == "/health":
        return respond("200 OK", json.dumps({"status": "ok"}), JSON_TYPE)

    if path == "/api/info":
        return respond(
            "200 OK",
            json.dumps(runtime_info(), ensure_ascii=False, indent=2),
            JSON_TYPE,
        )

    return respond("404 Not Found", json.dumps({"error": "not found"}), JSON_TYPE)


# 兼容某些 WSGI 服务器习惯查找 application 变量名
application = app


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"listening on 0.0.0.0:{port}", flush=True)
    make_server("0.0.0.0", port, app).serve_forever()
