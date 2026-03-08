# Week 4 Starter App

一个用于练习自动化开发工作流的最小全栈示例项目。

- 后端：FastAPI + SQLAlchemy + SQLite
- 前端：静态 HTML/CSS/JS（由 FastAPI 提供）
- 测试：pytest + FastAPI TestClient
- 代码质量：black、ruff、pre-commit

项目包含两个核心功能域：

- Notes：创建、查询、搜索笔记
- Action Items：创建待办事项、标记完成

## 项目结构

```text
backend/                # FastAPI 应用
  app/
    main.py             # 应用入口
    db.py               # 数据库连接与种子初始化
    models.py           # SQLAlchemy 模型
    schemas.py          # Pydantic 模型
    routers/            # API 路由
    services/           # 纯函数服务（如 action item 提取）
  tests/                # pytest 测试
frontend/               # 静态前端页面
data/                   # SQLite 数据与 seed.sql
docs/                   # 任务与设计文档
```

## 设置与运行

以下命令均在仓库根目录（`week4/`）执行。

### 1) 准备 Python 环境

```bash
conda activate cs146s
```

### 2) 安装依赖

```bash
pip install fastapi uvicorn sqlalchemy python-dotenv pydantic pytest httpx
```

### 3) （可选）安装并启用 pre-commit

```bash
pip install black ruff pre-commit
pre-commit install
```

### 4) 启动应用

Linux / macOS（使用 Makefile）：

```bash
make run
```

Windows（PowerShell）：

```bash
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

启动后访问：

- 前端页面：`http://127.0.0.1:8000/`
- OpenAPI 文档：`http://127.0.0.1:8000/docs`

### 数据库与种子说明

- 默认数据库路径：`./data/app.db`
- 可通过环境变量 `DATABASE_PATH` 覆盖数据库文件位置
- 应用首次启动会自动建表
- 当数据库文件首次创建时，会自动执行 `data/seed.sql`
- 也可手动执行：

```bash
make seed
```

## API 端点与功能

### Notes

- `GET /notes/`：返回全部笔记
- `POST /notes/`：创建笔记
- `GET /notes/search/?q=keyword`：按标题或内容搜索（`q` 为空时返回全部）
- `GET /notes/{note_id}`：按 ID 获取笔记，不存在返回 `404`

示例请求（创建 note）：

```json
{
  "title": "Test",
  "content": "Hello world"
}
```

### Action Items

- `GET /action-items/`：返回全部待办事项
- `POST /action-items/`：创建待办项（默认 `completed=false`）
- `PUT /action-items/{item_id}/complete`：将待办项标记为完成，不存在返回 `404`

示例请求（创建 action item）：

```json
{
  "description": "Ship it"
}
```

### Root / Static

- `GET /`：返回 `frontend/index.html`
- `GET /static/*`：提供静态资源（`styles.css`、`app.js`）

## 运行测试套件

Linux / macOS：

```bash
make test
```

Windows：

```bash
pytest -q backend/tests
```

当前测试文件：

- `backend/tests/test_notes.py`：笔记创建、列表、搜索
- `backend/tests/test_action_items.py`：待办创建、完成状态更新
- `backend/tests/test_extract.py`：文本 action item 提取逻辑

## 开发辅助命令

格式化并自动修复：

```bash
make format
```

仅执行 lint：

```bash
make lint
```
