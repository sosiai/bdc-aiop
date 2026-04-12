# BDC-AIOP

新会话先读本文件；进入 `frontend/` 或 `services/*/` 时再读对应局部 `CLAUDE.md`。`docs/` 按需读取。

## 技术栈

| 类别 | 技术选型 |
|------|----------|
| 后端 | FastAPI + SQLModel + Pydantic v2 + aio-pika + uv |
| 前端框架 | React 18 + Vite + TypeScript + Shadcn/UI + Tailwind CSS |
| 前端工程 | TanStack Router/Query/Table + Zustand + pnpm |
| 数据库 | PostgreSQL 16+ + pgvector；迁移统一由Alembic管理（`services/main-api/migrations/`） |
| 缓存 | Redis 7（仅缓存，非主存储） |
| 消息队列 | RabbitMQ 3.x |
| 对象存储 | MinIO（开发）/ 政务云OSS（生产），统一通过boto3封装 |
| 容器 | Docker + Docker Compose V5 |

## 常用命令
```bash
docker compose up                        # 启动全栈
cd frontend && pnpm dev                  # 前端开发服务器
cd frontend && pnpm run generate-client  # 后端路由/Schema 变更后必须执行并提交产物
pytest services//tests/            # 后端测试
cd frontend && pnpm test                 # 前端测试
```

## 全局硬约束

- **服务隔离**：服务间只能通过 REST API 或 MQ 通信，禁止直接 import 其他服务模块
- **API 响应**：`{ "success": bool, "data": any, "message": str, "code": int }`
- **数据库**：表主键使用自增整型，禁止使用 UUID 作为主键；软删除（`is_deleted` + `deleted_at`）；时间统一 UTC；面积/金额用 `NUMERIC(12,4)`
- **权限格式**：`{子系统}:{资源}:{操作}`，例如 `dg:ocr:submit`
- **MQ**：队列与消息约定见 `docs/06-detail-design/mq-message-schema.md`
- **前端**：禁止硬编码菜单/导航/下拉，必须通过 API 获取；后端 Schema 变更后必须执行 `pnpm run generate-client`

## 文档索引

`docs/00-overview.md` · `01-requirements/` · `02-design/` · `03-architecture/` · `04-data-model/` · `05-api/` · `06-detail-design/` · `07-testing/` · `08-deployment/`

## Active Technologies
- Python 3.11+ (FastAPI后端), React 18 + TypeScript (前端) + FastAPI, SQLModel, Pydantic v2, aio-pika, React 18, TanStack Router/Query/Table, Shadcn/UI, Tailwind CSS, Zustand (002-ocr-template-validation)
- PostgreSQL 16+ (主数据), MinIO (对象存储), Redis (缓存) (002-ocr-template-validation)

## Recent Changes
- 002-ocr-template-validation: Added Python 3.11+ (FastAPI后端), React 18 + TypeScript (前端) + FastAPI, SQLModel, Pydantic v2, aio-pika, React 18, TanStack Router/Query/Table, Shadcn/UI, Tailwind CSS, Zustand

<!-- code-review-graph MCP tools -->
## MCP Tools: code-review-graph

**IMPORTANT: This project has a knowledge graph. ALWAYS use the
code-review-graph MCP tools BEFORE using Grep/Glob/Read to explore
the codebase.** The graph is faster, cheaper (fewer tokens), and gives
you structural context (callers, dependents, test coverage) that file
scanning cannot.

### When to use graph tools FIRST

- **Exploring code**: `semantic_search_nodes` or `query_graph` instead of Grep
- **Understanding impact**: `get_impact_radius` instead of manually tracing imports
- **Code review**: `detect_changes` + `get_review_context` instead of reading entire files
- **Finding relationships**: `query_graph` with callers_of/callees_of/imports_of/tests_for
- **Architecture questions**: `get_architecture_overview` + `list_communities`

Fall back to Grep/Glob/Read **only** when the graph doesn't cover what you need.

### Key Tools

| Tool | Use when |
|------|----------|
| `detect_changes` | Reviewing code changes — gives risk-scored analysis |
| `get_review_context` | Need source snippets for review — token-efficient |
| `get_impact_radius` | Understanding blast radius of a change |
| `get_affected_flows` | Finding which execution paths are impacted |
| `query_graph` | Tracing callers, callees, imports, tests, dependencies |
| `semantic_search_nodes` | Finding functions/classes by name or keyword |
| `get_architecture_overview` | Understanding high-level codebase structure |
| `refactor_tool` | Planning renames, finding dead code |

### Workflow

1. The graph auto-updates on file changes (via hooks).
2. Use `detect_changes` for code review.
3. Use `get_affected_flows` to understand impact.
4. Use `query_graph` pattern="tests_for" to check coverage.
