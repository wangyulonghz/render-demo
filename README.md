# render-demo

Render 免费层部署链路验证服务（Python 标准库，无第三方依赖）。

## 接口

| 路径 | 说明 |
|---|---|
| `GET /` | 首页，显示运行状态 |
| `GET /health` | 健康检查 |
| `GET /api/info` | 运行时信息（Python 版本、区域、运行时长） |

## 本地运行

```bash
PORT=8000 python3 app.py
```

## 部署到 Render

Render 会读取 `Procfile` 的 `web:` 行启动服务，`runtime.txt` 指定 Python 版本。
