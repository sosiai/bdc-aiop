# 核心命令

## 开发环境

```bash
make dev-up / dev-down / logs s=<service>
```

## 后端（在 services/\<name\>/ 下）

```bash
uv sync
uv run uvicorn app.main:app --reload --port 8000
uv run pytest
uv run alembic upgrade head                           # 仅 main-api
uv run alembic revision --autogenerate -m "描述"     # 仅 main-api
```

## 前端

```bash
pnpm dev / build / lint / type-check
pnpm run generate-client    # ⚠️ 后端 Schema 变更后必须执行
```

## Worker（院内）

```bash
uv run python -m worker.main
docker compose -f compose.worker.yml up -d
```
