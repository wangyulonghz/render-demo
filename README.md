# render-demo

零依赖 Python 部署链路验证服务（仅用标准库，无第三方依赖）。同一个 `app.py` 可部署到 Vercel 或 Render。

## 接口

| 路径 | 说明 |
|---|---|
| `GET /` | 首页，显示运行状态 |
| `GET /health` | 健康检查（返回 `{"status":"ok"}`） |
| `GET /api/info` | 运行时信息（Python 版本、区域、平台、运行时长） |

## 本地运行

```bash
python3 app.py          # 默认 8000 端口
PORT=9000 python3 app.py
```

## 部署到 Vercel（推荐，Hobby 免费计划，无需绑卡）

根目录 `app.py` 定义顶层 `app`（WSGI callable），Vercel 自动识别为 Python 运行时，所有请求路由到它。无需 Start Command、无需 PORT、无需 framework。

1. https://vercel.com/new 用 GitHub 登录，Import 本仓库
2. Framework Preset 选 **Other**，Root Directory 用默认 `.`
3. Build Command / Output Directory 留空
4. 点 Deploy

## 部署到 Render（免费层，新账号可能被要求绑卡）

Render 读取 `Procfile` 的 `web:` 行启动，`runtime.txt` 指定 Python 版本：

- Build Command: `pip install -r requirements.txt`
- Start Command: `python3 app.py`
