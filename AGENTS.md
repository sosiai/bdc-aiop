# BDC-AIOP — 不动产智能运维平台
# Immovable Property AI Operations Platform

> **每次新会话必须首先读取本文件**，再读取对应子服务的局部 AGENTS.md，细节按需读取 `docs/`。

---

## 一、项目概况

| 项 | 内容 |
|---|---|
| 项目简称 | BDC-AIOP |
| 当前阶段 | 需求分析 + 原型设计（初版需求文档已完成，模板验证界面有初版设计和前端代码）|
| 第一期重点 | 不动产数据深度治理 OCR 平台 |
| 后续子系统 | 监控预警、工单、知识库、主机管理、智能分析、数据处理、流程编排、效率工具 |
| 数据规模 | 千万级不动产文档 |
| 部署约束 | 政务云（主服务）+ 院内服务器（OCR Worker）；**单向网络**：院内→政务云，反向不通 |

---

## 二、技术栈

**后端**：FastAPI + SQLModel + Pydantic v2 + aio-pika + uv
**前端**：React 18 + Vite + TypeScript + Shadcn/UI + Tailwind + TanStack Router/Query/Table + Zustand + pnpm
**数据库**：PostgreSQL 16+（pg_vector）+ Redis 7（仅缓存）
**消息队列**：RabbitMQ 3.x，政务云部署，院内 Worker 主动拉取
**对象存储**：MinIO（开发）/ 阿里云 OSS（生产），boto3 统一封装
**OCR**：Qwen2-VL via Ollama，院内 GPU 本地推理
**容器**：Docker + Docker Compose V5
**后端基础模板**：fastapi/full-stack-fastapi-template
**数据库迁移**：Alembic，统一在 `services/main-api/migrations/` 管理

> 架构与选型见 `docs/03-architecture/`，网络拓扑见 `docs/03-architecture/network-topology.md`

---

## 三、目录结构

```
bdc-aiop/
├── AGENTS.md
├── Codex.local.md                  # 本地覆盖，不提交 Git
├── Makefile
├── .env.example
│
├── docs/
│   ├── 01-requirements/             # 需求分析（初版已完成）
│   ├── 02-design/                   # 界面交互设计（模板验证页面有初版）
│   ├── 03-architecture/             # 架构设计、网络拓扑、ADR
│   ├── 04-data-model/               # ERD、数据库约定
│   ├── 05-api/                      # 接口文档、权限矩阵
│   ├── 06-detail-design/            # OCR流程、MQ消息、上传、RBAC 详细设计
│   ├── 07-testing/                  # 测试用例、性能测试方案
│   └── 08-deployment/               # 分环境部署运维手册
│
├── packages/
│   └── shared/                      # 跨服务共享包，pip install -e
│       └── bdc_aiop_shared/         # 枚举、BaseModel、统一响应、MQ消息体、连接池基类
│
├── services/
│   ├── main-api/                    # 政务云：认证 / RBAC / 非OCR子系统
│   │   ├── AGENTS.md
│   │   ├── migrations/              # Alembic，管理全库迁移
│   │   └── app/
│   │       ├── core/                # config / database / redis / security
│   │       ├── platform/auth/       # JWT 认证
│   │       ├── platform/rbac/       # Role / Permission / Menu
│   │       └── systems/             # monitoring / workorder / knowledge /
│   │                                # analytics / host_mgmt / data_pipeline /
│   │                                # workflow / toolkit
│   ├── ocr-api/                     # 政务云：OCR任务管理 / 结果回写 / 模板 / 主数据
│   │   ├── AGENTS.md
│   │   └── app/
│   │       ├── core/                # config / database / mq_producer
│   │       └── systems/data_governance/  # ocr / template / property
│   ├── archive-api/                 # 政务云：档案上传 / 预处理 / 发布MQ任务
│   │   ├── AGENTS.md
│   │   └── app/
│   │       ├── core/                # config / database / storage / mq_producer
│   │       └── systems/data_governance/archive/
│   └── ocr-worker/                  # 院内：消费MQ / Ollama推理 / 结果回传 / 心跳
│       ├── AGENTS.md
│       ├── compose.worker.yml
│       └── worker/
│           ├── consumer/            # high / normal / low 优先级
│           ├── processor/           # ocr_processor / result_publisher / retry_handler
│           ├── scheduler/           # cron_jobs / health_reporter（30s）
│           └── ollama/parsers/      # cert / land / contract
│
├── frontend/
│   ├── AGENTS.md
│   └── src/
│       ├── platform/                # layout / 公共组件 / hooks / store / api client
│       ├── systems/                 # data_governance / monitoring / workorder / …
│       └── routes/                  # TanStack Router，_app/ 下按子系统分组
│
├── infra/                           # rabbitmq / postgres / nginx / grafana
└── deploy/
    ├── compose.dev.yml              # 开发，一键启动全部服务
    ├── compose.gov-cloud.yml        # 政务云
    └── compose.intranet.yml         # 院内（worker + ollama）
```

---

## 四、核心命令

```bash
# 开发环境
make dev-up / dev-down / logs s=<service>

# 后端（在各 services/<n>/ 下）
uv sync
uv run uvicorn app.main:app --reload --port 8000
uv run pytest
uv run alembic upgrade head                           # 仅 main-api
uv run alembic revision --autogenerate -m "描述"     # 仅 main-api

# 前端
pnpm dev / build / lint / type-check
pnpm run generate-client    # ⚠️ 后端 Schema 变更后必须执行

# Worker（院内）
uv run python -m worker.main
docker compose -f compose.worker.yml up -d
```

---

## 五、关键约定

**API 响应**：`{ "success": bool, "data": any, "message": str, "code": int }`

**路由前缀**

| 前缀 | 服务 |
|---|---|
| `/api/v1/auth`、`/api/v1/admin` | main-api |
| `/api/v1/dg/archive` | archive-api |
| `/api/v1/dg/ocr`、`/dg/template`、`/dg/property` | ocr-api |
| `/api/v1/mon`、`/wo`、`/kb`、`/bi`、`/hm`、`/dp`、`/wf`、`/tk` | main-api |

**权限格式**：`{子系统}:{资源}:{操作}`，例：`dg:ocr:submit`、`mon:alerts:manage`
> 完整权限矩阵见 `docs/05-api/permission-matrix.md`

**MQ 队列**：`ocr.priority.high/normal/low` + `ocr.result` + `ocr.worker.health` + `ocr.dlq`
> 详细设计见 `docs/06-detail-design/mq-message-schema.md`

**数据库**：UUID 主键、软删除（`is_deleted` + `deleted_at`）、UTC 时间、`NUMERIC(12,4)` 存面积/金额
> 完整约定见 `docs/04-data-model/`

**跨服务通信**：只能通过 API 或 MQ，禁止直接 import 其他服务的模块

---

## 六、新增子系统 Checklist

- [ ] 后端：新建目录 → models/schemas/crud/routes → 注册 main.py → Alembic 迁移 → 补充 `docs/05-api/`
- [ ] 前端：新建 `systems/{name}` → 路由文件 → Sidebar 菜单 → `pnpm run generate-client`
- [ ] 更新本文件路由前缀表格 + `docs/03-architecture/service-decomposition.md`

---

## 七、当前状态

**已完成**：
- ✅ 项目初始化（目录结构、基础模板、Docker Compose 配置）
- ✅ 架构设计、技术选型、初版需求文档
- ✅ 模板验证界面初版（设计 + 前端代码）

**进行中**：需求分析细化、原型设计

**下一步**：main-api 平台层 → archive-api → ocr-api → ocr-worker → 前端

### 开发环境服务地址

| 服务 | 地址 | 状态 |
|------|------|------|
| PostgreSQL 16 + pgvector | `localhost:5432` | ✅ 运行中 |
| RabbitMQ Management | http://localhost:15672 (guest/guest) | ✅ 运行中 |
| MinIO Console | http://localhost:9001 (minioadmin/minioadmin) | ✅ 运行中 |
| Redis | `localhost:6379` | ✅ 运行中 |

> 详细里程碑见 `docs/00-overview.md`

