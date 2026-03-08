# ARCHITECTURE

本文基于当前代码库实现（`week4`）进行架构梳理，采用 C4 模型描述系统。

- 系统名称：Modern Software Dev Starter (Week 4)
- 架构风格：单体后端 + 静态前端 + SQLite
- 核心业务域：Notes、Action Items

## 1. Context（系统上下文）

### 1.1 系统边界与外部参与者
系统边界内：
- FastAPI 应用（同时提供 API 与静态资源）
- 浏览器端静态页面（HTML/CSS/JS）
- 本地 SQLite 数据库文件

系统边界外：
- 最终用户（通过浏览器交互）
- 开发者/CI（通过 pytest + TestClient 调用 API）
- 本地文件系统（存放 `data/app.db` 与 `data/seed.sql`）

### 1.2 系统上下文图

```mermaid
flowchart LR
    U[最终用户] -->|HTTP 请求| S[Week4 系统\nFastAPI + Static Frontend]
    CI[开发者/CI] -->|pytest/TestClient| S
    S -->|SQL 读写| DB[(SQLite)]
    S -->|读取 seed 与 DB 文件| FS[(Local File System)]
```

### 1.3 主要交互
- 用户访问 `/` 获取页面，并通过 `/notes/*`、`/action-items/*` API 完成读写。
- 后端在启动时建表并按需导入 seed 数据，运行期通过 SQLAlchemy 访问 SQLite。
- 测试使用进程内 TestClient 复用同一路由进行回归验证。

### 1.4 职责、输入输出、技术选型理由
- 职责：提供一个最小可运行全栈应用，支持笔记与待办事项的核心流程。
- 输入：HTTP 路径参数、查询参数、JSON 请求体、环境变量（`DATABASE_PATH`）、启动事件。
- 输出：JSON 响应、静态文件响应、数据库持久化结果。
- 选型理由：
  - FastAPI：开发效率高、类型友好、自动 OpenAPI。
  - SQLite：零运维、易迁移，适合教学与本地实验。
  - 原生前端：无打包链路，降低环境复杂度。

## 2. Container（容器层）

### 2.1 容器图

```mermaid
flowchart LR
    Browser[前端容器\nindex.html + app.js + styles.css] -->|HTTP/JSON| API[服务容器\nFastAPI Monolith]
    API -->|SQLAlchemy + SQL| DB[(数据库容器\nSQLite app.db)]
    Test[测试容器\npytest + TestClient] -->|进程内 HTTP 调用| API

    subgraph Optional[逻辑容器（当前状态）]
        GW[网关容器\n未独立部署\n由 FastAPI 入口承载]
        MQ[消息容器\n当前未引入]
    end
```

### 2.2 容器职责、输入输出、选型理由

#### A. 前端容器（Browser UI）
- 职责：渲染表单与列表，发起创建/查询/完成操作。
- 输入：用户输入、后端 JSON。
- 输出：`fetch` 请求（`/notes/`、`/action-items/` 等）、页面 DOM 更新。
- 选型理由：静态资源轻量，便于快速验证 API。

#### B. 服务容器（FastAPI）
- 职责：
  - 暴露 Notes 与 Action Items REST API。
  - 提供 `/` 与 `/static/*` 静态资源。
  - 在 startup 中建表并按需 seed 数据。
- 输入：HTTP 请求、DB 会话依赖。
- 输出：JSON、HTTP 状态码、数据库事务结果。
- 选型理由：单体服务足以承载当前规模，调试与测试成本低。

#### C. 数据库容器（SQLite）
- 职责：持久化 `notes` 与 `action_items` 数据。
- 输入：SQL 语句（增删改查）。
- 输出：结果集与落盘状态。
- 选型理由：文件型数据库便于本地开发与测试隔离。

#### D. 测试容器（pytest + TestClient）
- 职责：验证路由行为与服务函数（如文本提取）。
- 输入：测试样例、临时数据库路径。
- 输出：测试通过/失败结果。
- 选型理由：无需独立部署即可端到端验证 API 行为。

#### E. 网关容器（当前实现说明）
- 职责：入口接入与路由分发。
- 输入/输出：HTTP 请求与响应。
- 现状：无独立网关，网关职责由 FastAPI 应用入口承担。
- 选型理由：当前流量和复杂度下无需额外网关层。

#### F. 消息容器（当前实现说明）
- 职责：异步事件分发（理论上）。
- 输入/输出：N/A。
- 现状：未引入消息队列。
- 选型理由：当前业务流程均为同步请求响应，无异步解耦刚需。

## 3. Component（组件层：服务容器内部）

### 3.1 组件图

```mermaid
flowchart TB
    Main[main.py\n应用装配]
    Notes[routers/notes.py\nNotes API]
    Actions[routers/action_items.py\nAction Items API]
    Schemas[schemas.py\nPydantic DTO]
    Models[models.py\nSQLAlchemy ORM]
    DBMod[db.py\nEngine/Session/事务/seed]
    Extract[services/extract.py\n提取服务]
    SQLite[(SQLite)]

    Main --> Notes
    Main --> Actions
    Main --> DBMod

    Notes --> Schemas
    Actions --> Schemas

    Notes --> Models
    Actions --> Models
    Notes --> DBMod
    Actions --> DBMod

    DBMod --> SQLite
    Models --> SQLite

    Notes -.可复用.-> Extract
    Actions -.可复用.-> Extract
```

### 3.2 组件职责、接口输入输出、技术选型理由

#### `main.py`（应用装配层）
- 职责：创建 app、挂载静态目录、注册路由、启动初始化。
- 输入：启动事件、根路由请求。
- 输出：完整 FastAPI 应用与首页响应。
- 选型理由：统一入口便于生命周期管理。

#### `routers/notes.py`（Notes 接口层）
- 职责：提供 `list/create/search/get`。
- 输入：`NoteCreate`、可选 `q`、`note_id`。
- 输出：`NoteRead`、`list[NoteRead]`、404。
- 选型理由：按资源聚合路由，接口边界清晰。

#### `routers/action_items.py`（Action Items 接口层）
- 职责：提供 `list/create/complete`。
- 输入：`ActionItemCreate`、`item_id`。
- 输出：`ActionItemRead`、`list[ActionItemRead]`、404。
- 选型理由：显式状态迁移接口（complete）便于理解与测试。

#### `schemas.py`（契约层）
- 职责：请求校验与响应序列化。
- 输入：HTTP JSON、ORM 实体。
- 输出：Pydantic 模型对象。
- 选型理由：让 API 契约独立于持久化层。

#### `models.py`（持久化模型层）
- 职责：定义 `notes` 与 `action_items` 表结构。
- 输入：来自路由层的实体变更。
- 输出：可持久化 ORM 实体。
- 选型理由：ORM 降低 CRUD 样板代码。

#### `db.py`（数据库基础设施层）
- 职责：构建引擎与会话、事务管理、依赖注入、seed 导入。
- 输入：`DATABASE_PATH`、`seed.sql`、会话生命周期事件。
- 输出：数据库会话与提交/回滚结果。
- 选型理由：集中管理 DB 生命周期，避免路由重复代码。

#### `services/extract.py`（领域服务层）
- 职责：从文本提取 action item 候选（规则驱动）。
- 输入：文本字符串。
- 输出：候选项列表。
- 选型理由：纯函数易测试、可独立迭代。

### 3.3 关键接口（输入/输出）
- `GET /notes/` -> `list[NoteRead]`
- `POST /notes/` + `NoteCreate` -> `NoteRead`
- `GET /notes/search/?q=...` -> `list[NoteRead]`
- `GET /notes/{note_id}` -> `NoteRead | 404`
- `GET /action-items/` -> `list[ActionItemRead]`
- `POST /action-items/` + `ActionItemCreate` -> `ActionItemRead`
- `PUT /action-items/{item_id}/complete` -> `ActionItemRead | 404`

## 4. Code（可选）关键模块组织建议

1. 引入 `repositories/`（可选）
   - 将 SQL 查询从路由层下沉，路由专注 HTTP 协议处理。
2. 强化 `services/` 领域边界
   - 将文本提取等规则集中在服务层，减少路由逻辑膨胀。
3. 统一错误响应模型
   - 增加标准错误 schema，降低前端分支处理复杂度。
4. 配置集中化
   - 将 DB 路径、seed 开关等配置收敛到统一配置对象，提升可维护性。

---

该文档仅描述当前代码状态与可演进方向，不引入超出当前实现的部署假设。