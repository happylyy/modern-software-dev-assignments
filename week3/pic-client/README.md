# Web Screenshot Assistant（week3/pic-client）

一个最小可用的网页截图工具：输入网址后，后端使用无头浏览器访问页面并截图，前端自动下载 PNG 文件。

## 功能特性

- 轻量分层架构（入口层 / 接口层 / 业务层）
- `POST /api/screenshot` 截图接口
- 前端 Vue 单页提交网址并下载二进制图片
- 返回 `image/png`，文件名格式：`screenshot_{domain}_{yyyyMMdd_HHmmss}.png`
- 基础安全校验：仅允许 `http/https`，拦截内网/保留地址（防 SSRF）

## 目录结构

```text
week3/pic-client/
├─ backend/
│  └─ app/
│     ├─ main.py                     # 入口：FastAPI 初始化、路由挂载、静态资源挂载
│     ├─ schemas.py                  # 请求/错误模型
│     ├─ routers/
│     │  └─ screenshot.py            # 接口层：参数校验与响应编排
│     └─ services/
│        └─ screenshot_service.py    # 业务层：Playwright 截图逻辑
├─ frontend/
│  ├─ index.html                     # Vue SPA 页面
│  ├─ app.js                         # 提交截图请求 + 下载二进制
│  └─ styles.css
├─ docs/
│  └─ requirements.md                # PRD
└─ requirements.txt
```

## 环境要求

- Python 3.10+
- 可用网络（用于访问目标网站）
- Chromium（通过 Playwright 安装）

## 安装依赖

在项目根目录执行（建议先激活你的 conda 环境）：

```bash
cd week3/pic-client
pip install -r requirements.txt
python -m playwright install chromium
```

如果你在本仓库内使用已有环境，也可直接用绝对解释器（示例）：

```bash
D:/appData/miniconda3/envs/cs146s/python.exe -m pip install -r requirements.txt
D:/appData/miniconda3/envs/cs146s/python.exe -m playwright install chromium
```

## 启动服务

在 `week3/pic-client` 目录下运行：

```bash
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

浏览器打开：

- `http://127.0.0.1:8000`

## API 说明

### `POST /api/screenshot`

- 请求体：

```json
{
  "url": "https://example.com"
}
```

- 成功响应：
  - `200 OK`
  - `Content-Type: image/png`
  - `Content-Disposition: attachment; filename="screenshot_example.com_20260304_120000.png"`

- 失败响应（统一结构）：

```json
{
  "code": "INVALID_URL",
  "message": "仅支持 http/https 协议"
}
```

常见状态码：

- `400` 无效网址
- `408` 截图超时
- `422` 目标不可访问
- `500` 服务异常

## 前端交互说明

- 输入完整网址（`http://` 或 `https://`）
- 点击“截图”后进入加载态，按钮禁用，避免重复提交
- 成功后自动下载 PNG，并显示“截图已下载：文件名”
- 失败时显示可读错误信息

## 设计说明（Layered Architecture）

- 入口层（`main.py`）
  - FastAPI 应用初始化
  - 路由挂载
  - 静态资源挂载
  - 全局错误结构统一
- 接口层（`routers/screenshot.py`）
  - HTTP 参数校验
  - 业务异常到 HTTP 状态码映射
  - 响应编排（返回 PNG 二进制）
- 业务层（`services/screenshot_service.py`）
  - URL 安全校验
  - Playwright 无头访问与截图
  - 文件名生成

## 常见问题

- 启动时报浏览器相关错误：
  - 先执行 `python -m playwright install chromium`
- 请求超时：
  - 目标网站较慢或不可达，接口会返回 `408/422`
- `uvicorn` 找不到模块：
  - 确认当前目录是 `week3/pic-client`
  - 或使用 `python -m uvicorn backend.app.main:app --reload`

## 快速自测（可选）

```bash
curl -X POST "http://127.0.0.1:8000/api/screenshot" \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com"}' \
  --output screenshot.png
```

若返回成功，你会在当前目录看到 `screenshot.png`。
