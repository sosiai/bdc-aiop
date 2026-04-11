# 核心命令

## 服务启动

```bash
# 基础设施（PostgreSQL / Redis / RabbitMQ / MinIO）
cd infra && docker compose up -d

# main-api
cd services/main-api && uv run fastapi dev app/main.py

# ocr-api
cd services/ocr-api && uv run fastapi dev app/main.py

# ocr-worker
cd services/ocr-worker && uv run python -m app.worker

# 前端
cd frontend && pnpm dev
```

## 数据库

```bash
# 检查连接
pg_isready -h localhost -p 5432 -U postgres

# 运行迁移
cd services/main-api && uv run alembic upgrade head

# 回滚
cd services/main-api && uv run alembic downgrade -1
```

## 前端构建

```bash
cd frontend
pnpm install
pnpm build     # 生产构建
pnpm dev       # 开发服务器
pnpm test      # 测试
```

## 常见检查

```bash
# API 健康检查
curl localhost:8000/api/v1/health

# 登录测试
curl -X POST localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"..."}'
```
