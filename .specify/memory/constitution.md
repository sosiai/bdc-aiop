# BDC-AIOP 核心宪章 (Constitution)

> **版本**: 1.2.0 | **状态**: 激活 (2026-03-24)  
> **核心原则**: 架构规范高于实现速度。所有 AI 生成的代码及人工 PR 必须通过此宪章校验。

---

## 1. 架构与跨服务规范 (不可协商)

* **完全通信隔离**: 服务间**仅允许**通过 REST API 或 RabbitMQ 通讯。
    * **严禁**跨服务代码 `import` 模块或共享数据库连接。
    * **网络流向**: 仅允许单向网络访问：**院内 (OCR Worker) → 政务云 (主服务)**。
* **多租户隔离**: 所有业务表**必须**包含 `division_id` 字段。应用层必须自动注入并过滤行政区划上下文。
* **依赖管理**: **严禁**引入 `CLAUDE.md` 未列出的新依赖。如需引入，必须先通过技术讨论并更新白名单。

---

## 2. 技术标准

### API 规范
* **标准响应外壳**: 统一采用以下格式，无一例外：
    ```json
    { "success": bool, "data": any, "message": str, "code": int }
    ```
* **权限字符串**: 统一格式为 `{子系统}:{资源}:{操作}`。
    * *示例*: `dg:ocr:submit`, `dg:template:create`, `dg:validation:approve`
* **异步通讯**: MQ 命名遵循 `ocr.priority.{level}`, `ocr.result`；必须使用手动 ACK 模式。

### 数据库规范 (PostgreSQL 16)
| 维度 | 强制规则 |
| :--- | :--- |
| **主键 (PK)** | **必须使用 UUID v4**。严禁使用自增整型 (Auto-increment ID)。 |
| **删除模式** | **严禁物理删除**。统一使用 `is_deleted` (bool) + `deleted_at` (datetime) 软删除。 |
| **时间字段** | **统一使用 UTC 格式** (ISO 8601)。严禁在数据库中存储本地时区。 |
| **数值精度** | 面积、金额等字段必须使用 `NUMERIC(12,4)`。 |

### 前端路由规范 (TanStack Router)
* **文件路由**: 路由统一定义在 `src/routes/` 目录下，严禁分散定义。
* **同步要求**: 新增菜单功能必须同步创建对应的路由文件，确保路由树与 UI 菜单逻辑严格对应。

---

## 3. 技术栈 (Stack)

* **后端**: Python 3.12+ | FastAPI | SQLModel (Pydantic v2) | aio-pika | uv
* **前端**: React 18 | Vite | TypeScript | Shadcn/UI | Tailwind | TanStack (Router/Query/Table)
* **基础设施**: PostgreSQL 16 (pg_vector) | Redis 7 | RabbitMQ 3.x | MinIO
* **AI 引擎**: Qwen3-VL (通过 Ollama 部署于院内 GPU)

---

## 4. 开发工作流

1.  **规格驱动 (Spec First)**: 任何功能开发前必须先编写 `.spec.md`，通过宪章合规性检查后再进入编码阶段。
2.  **原子提交**: 每个功能分支对应一个独立的 Task。**任务完成即提交 (Commit per Task)**，确保提交历史的可追溯性。
3.  **测试保障 (TDD)**: 实现前必须先写测试；所有变更后必须运行 `lint` 和 `type-check`。
4.  **结构化日志**: 所有日志必须包含 `timestamp`, `service`, `level`, `message`, `context` 等核心字段。