# BDC-AIOP

新会话先读本文件；进入 `frontend/` 或 `services/*/` 时再读对应局部 `CLAUDE.md`。`docs/` 按需读取，不默认展开。

## 项目事实

- 后端：FastAPI + SQLModel + Pydantic v2 + aio-pika + uv
- 前端：React 18 + Vite + TypeScript + TanStack Router/Query/Table + Zustand + pnpm
- 数据库：PostgreSQL 16+ + pgvector，迁移统一在 `services/main-api/migrations/`
- 基础设施：Redis、RabbitMQ、MinIO / OSS、Docker Compose

## 全局硬约束

- 服务间只能通过 REST API 或 MQ 通信，禁止直接 import 其他服务模块
- API 响应格式统一为 `{ "success": bool, "data": any, "message": str, "code": int }`
- 表主键使用自增整型，禁止使用 UUID 作为主键
- 软删除统一使用 `is_deleted` + `deleted_at`
- 时间统一 UTC
- 面积、金额等精度字段使用 `NUMERIC(12,4)`
- 权限格式统一为 `{子系统}:{资源}:{操作}`，例如 `dg:ocr:submit`
- 前端禁止硬编码菜单、导航、下拉和业务字典，必须来自 API 或配置源
- 后端 Schema 变更后，前端必须执行 `pnpm run generate-client`

## 数据库安全约束（强制）

**禁止任何对数据库表和数据的删除操作！**
- 禁止 DROP TABLE、DROP INDEX、DROP SEQUENCE 等 DDL 删除操作
- 禁止 DELETE、TRUNCATE 等数据删除操作
- 禁止 DROP DATABASE、DROP SCHEMA 等数据库/Schema 删除操作
- 如需删除表或数据，必须经过明确同意和授权才能执行

## 额外说明

- MQ 队列和消息约定按 `docs/06-detail-design/mq-message-schema.md`
- 需要设计细节时，再按需查阅 `docs/`

# CLAUDE.md
Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.
**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.
## 1. Think Before Coding
**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.