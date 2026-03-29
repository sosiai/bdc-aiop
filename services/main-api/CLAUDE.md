# Main API

负责平台认证、RBAC 与非 OCR 子系统。

## 目录锚点

- `app/core/`
- `app/platform/auth/`
- `app/platform/rbac/`
- `app/systems/`
- `migrations/`

## 本地约束

- 仅承载平台层与非 OCR 业务，不处理 OCR 任务流转
- 对外路由主要包含 `/api/v1/auth`、`/api/v1/admin`、`/api/v1/mon`、`/api/v1/wo`、`/api/v1/kb`、`/api/v1/bi`、`/api/v1/hm`、`/api/v1/dp`、`/api/v1/wf`、`/api/v1/tk`
- 数据库迁移统一由本服务下的 `migrations/` 管理
- 涉及权限、菜单、认证变更时，同时检查 `docs/05-api/`

## 验证

- 运行测试：`uv run pytest`
- 迁移检查：`uv run alembic upgrade head`

全局约定见根目录 `CLAUDE.md`。
