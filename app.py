#!/usr/bin/env python3
"""Render 免费层测试服务：验证部署链路是否通畅。

提供:
  GET /        首页，显示运行状态
  GET /health  健康检查（用于 keep-alive 探活）
  GET /api/info 返回运行时信息
"""
import os
import sys
import platform
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer

START = datetime.now(timezone.utc)


def runtime_info():
    return {
        "status": "ok",
        "service": "render-demo",
        "started_at": START.isoformat(),
        "uptime_seconds": int((datetime.now(timezone.utc) - START).total_seconds()),
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "region": os.environ.get("RENDER_REGION", "unknown"),
        "hostname": os.environ.get("RENDER_INSTANCE_ID", "unknown"),
        "render": bool(os.environ.get("RENDER")),
    }


INDEX = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Render 部署验证</title>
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
  <p style="color:#8b949e;margin:0">Render 免费层 · 服务已成功启动</p>
  <dl>
    <dt>Python</dt><dd>{python}</dd>
    <dt>区域</dt><dd>{region}</dd>
    <dt>已运行</dt><dd>{uptime} 秒</dd>
    <dt>接口</dt><dd><code>/health</code> <code>/api/info</code></dd>
  </dl>
</div></body></html>
"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        raw = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        import json

        path = self.path.split("?")[0]
        if path == "/":
            info = runtime_info()
            self._send(200, INDEX.format(
                python=info["python"], region=info["region"],
                uptime=info["uptime_seconds"]), "text/html; charset=utf-8")
        elif path == "/health":
            self._send(200, json.dumps({"status": "ok"}))
        elif path == "/api/info":
            self._send(200, json.dumps(runtime_info(), ensure_ascii=False, indent=2))
        else:
            self._send(404, json.dumps({"error": "not found"}))

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"listening on 0.0.0.0:{port}", flush=True)
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
