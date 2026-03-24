请完整读取 CLAUDE.md，理解项目全貌后，执行以下初始化任务。

## 任务1：克隆后端基础模板

git clone https://github.com/fastapi/full-stack-fastapi-template.git _template
将 _template/backend/ 的内容复制到 services/main-api/
将 _template/frontend/ 的内容复制到 frontend/
将 _template/compose.yml 复制到 deploy/compose.dev.yml
删除 _template/

## 任务2：创建完整目录骨架

按照 CLAUDE.md 的目录结构，创建所有缺失的目录和占位文件：

packages/shared/bdc_aiop_shared/
  __init__.py
  models/__init__.py
  models/base.py        # 占位，写 TODO 注释
  models/enums.py       # 占位
  schemas/__init__.py
  schemas/response.py   # 占位
  schemas/pagination.py # 占位
  mq/__init__.py
  mq/topology.py        # 占位
  mq/messages.py        # 占位
  mq/connection.py      # 占位
packages/shared/pyproject.toml

services/ocr-api/
services/archive-api/
services/ocr-worker/
  每个服务创建：CLAUDE.md（占位）、Dockerfile（占位）、pyproject.toml、app/（或worker/）骨架目录

frontend/src/platform/
frontend/src/systems/data_governance/
frontend/src/systems/monitoring/
frontend/src/routes/

docs/01-requirements/
docs/02-design/
docs/03-architecture/
docs/04-data-model/
docs/05-api/
docs/06-detail-design/
docs/07-testing/
docs/08-deployment/
docs/00-overview.md     # 写入项目概述和 Phase 1-7 里程碑占位

infra/rabbitmq/definitions.json   # 占位
infra/postgres/init.sql           # 写入 CREATE EXTENSION IF NOT EXISTS vector;
infra/nginx/nginx.conf            # 占位
infra/grafana/dashboards/         # 空目录

deploy/compose.gov-cloud.yml      # 占位
deploy/compose.intranet.yml       # 占位

## 任务3：创建根目录配置文件

Makefile，包含以下 target：
  dev-up:   docker compose -f deploy/compose.dev.yml up -d
  dev-down: docker compose -f deploy/compose.dev.yml down
  logs:     docker compose -f deploy/compose.dev.yml logs -f $(s)

.env.example，包含以下分组变量（值全部留空或填示例）：
  # PostgreSQL
  POSTGRES_SERVER=localhost
  POSTGRES_PORT=5432
  POSTGRES_DB=bdc_aiop
  POSTGRES_USER=postgres
  POSTGRES_PASSWORD=

  # Redis
  REDIS_HOST=localhost
  REDIS_PORT=6379

  # RabbitMQ
  RABBITMQ_HOST=localhost
  RABBITMQ_PORT=5672
  RABBITMQ_USER=guest
  RABBITMQ_PASSWORD=
  RABBITMQ_VHOST=/

  # Storage
  STORAGE_BACKEND=minio
  MINIO_ENDPOINT=localhost:9000
  MINIO_ACCESS_KEY=
  MINIO_SECRET_KEY=
  MINIO_BUCKET=bdc-aiop-docs
  OSS_ENDPOINT=
  OSS_ACCESS_KEY=
  OSS_SECRET_KEY=
  OSS_BUCKET=

  # OCR Worker（院内）
  OLLAMA_HOST=http://localhost:11434
  OLLAMA_MODEL=qwen2-vl

  # Auth
  SECRET_KEY=
  ACCESS_TOKEN_EXPIRE_MINUTES=30
  REFRESH_TOKEN_EXPIRE_DAYS=7

.gitignore，包含 Python / Node / Docker / IDE 标准忽略规则，以及：
  .env
  CLAUDE.local.md

## 任务4：扩展 compose.dev.yml

在从模板复制过来的基础上，增加以下服务：
- rabbitmq:
    image: rabbitmq:3-management
    ports: 5672, 15672
    environment: RABBITMQ_DEFAULT_USER / RABBITMQ_DEFAULT_PASS
    volumes: ./infra/rabbitmq/definitions.json 预加载
- minio:
    image: minio/minio
    ports: 9000, 9001
    command: server /data --console-address ":9001"
- 修改 postgres image 为 pgvector/pgvector:pg16
  并挂载 ./infra/postgres/init.sql
- 保留模板原有的 backend / frontend 服务，暂不修改

## 任务5：为每个子服务创建局部 CLAUDE.md

services/main-api/CLAUDE.md
services/ocr-api/CLAUDE.md
services/archive-api/CLAUDE.md
services/ocr-worker/CLAUDE.md
frontend/CLAUDE.md

每个文件包含：
1. 本服务的职责一句话说明
2. 启动命令
3. 关键目录说明
4. 与其他服务的通信方式（API 或 MQ）
5. 一行：「全局约定见根目录 CLAUDE.md」

## 任务6：验证

执行 docker compose -f deploy/compose.dev.yml up -d
等待所有服务启动，检查：
- PostgreSQL 是否正常（含 pg_vector 扩展）
- RabbitMQ Management UI 是否可访问（localhost:15672）
- MinIO Console 是否可访问（localhost:9001）
- 原模板的 backend 和 frontend 是否正常

输出每个服务的访问地址和状态。
如有启动失败，自动排查并修复后重试。

## 完成后

更新 CLAUDE.md 第七章「当前状态」：
将「项目初始化」标记为已完成，并记录实际的服务访问地址。
