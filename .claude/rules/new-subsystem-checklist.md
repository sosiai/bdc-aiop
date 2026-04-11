# 新增子系统步骤

当新增一个子系统（如 `services/xxx-api/`）时，按以下步骤操作：

## 1. 创建服务骨架

```bash
mkdir -p services/xxx-api/app/api/routes
mkdir -p services/xxx-api/app/models
mkdir -p services/xxx-api/app/schemas
mkdir -p services/xxx-api/tests
```

## 2. 创建 CLAUDE.md

在 `services/xxx-api/CLAUDE.md` 中定义该服务的职责、API 路由、数据模型约定。

## 3. 数据库迁移

```bash
cd services/main-api && uv run alembic revision --autogenerate -m "add xxx"
cd services/main-api && uv run alembic upgrade head
```

## 4. API 路由注册

在 `app/main.py` 或 `app/api/__init__.py` 中注册新路由。

## 5. 前端对接（如需要）

- 在 `frontend/vite.config.ts` 添加代理规则
- 在 `frontend/src/routeTree.gen.ts` 添加路由
- 更新权限矩阵文档 `docs/05-api/permission-matrix.md`

## 6. Docker Compose

在 `infra/docker-compose.yml` 中添加服务定义。
