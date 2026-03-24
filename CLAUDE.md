# BDC-AIOP — 不动产智能运维平台

新会话：先读本文件 → 再读相关子服务 CLAUDE.md → 按需读 docs/

---

## 项目概况

- **当前阶段**：需求分析 + 原型设计（第一期：不动产数据治理 OCR 平台）
- **部署约束**：政务云（主服务）+ 院内服务器（OCR Worker）；**单向网络**：院内 → 政务云
- **架构详情**：`docs/03-architecture/`，网络拓扑 `docs/03-architecture/network-topology.md`

---

## 技术栈

- **后端**：FastAPI + SQLModel + Pydantic v2 + aio-pika + uv
- **前端**：React 18 + Vite + TypeScript + Shadcn/UI + Tailwind + TanStack Router/Query/Table + Zustand + pnpm
- **数据库**：PostgreSQL 16+（pg_vector）+ Redis 7（缓存）
- **消息队列**：RabbitMQ 3.x
- **对象存储**：MinIO（开发）/ 阿里云 OSS（生产）
- **OCR**：Qwen2-VL via Ollama，院内 GPU 推理
- **容器**：Docker + Docker Compose V5

---

## 目录结构
```
bdc-aiop/
├── docs/                  # 需求/架构/接口/部署文档
├── packages/shared/       # 跨服务共享包
├── services/
│   ├── main-api/          # 认证 / RBAC / 非OCR子系统
│   ├── ocr-api/           # OCR任务管理 / 模板 / 主数据
│   ├── archive-api/       # 档案上传 / 预处理 / MQ任务
│   └── ocr-worker/        # MQ消费 / Ollama推理 / 结果回传
├── frontend/
├── infra/                 # PostgreSQL / RabbitMQ / Redis / Nginx
└── deploy/                # Docker Compose 配置
```

---

## 关键约定

**API 响应**：`{ "success": bool, "data": any, "message": str, "code": int }`

**权限格式**：`{子系统}:{资源}:{操作}`，例：`dg:ocr:submit`
完整权限矩阵：`docs/05-api/permission-matrix.md`

**MQ 队列**：`ocr.priority.high/normal/low` + `ocr.result` + `ocr.worker.health` + `ocr.dlq`

**数据库**：UUID 主键、软删除（`is_deleted` + `deleted_at`）、UTC 时间、`NUMERIC(12,4)` 存面积/金额

**跨服务通信**：只能通过 API 或 MQ，**禁止直接 import 其他服务模块**

---

## 参考文档

- 核心命令：`rules/core-commands.md`
- 开发服务地址：`rules/dev-services.md`
- 新增子系统步骤：`rules/new-subsystem-checklist.md`

## Active Technologies
- TypeScript 5.x (frontend), Python 3.11+ (backend) + React 18, Vite, TanStack Router/Query/Table, Shadcn/UI, Tailwind CSS, Zustand (frontend); FastAPI, SQLModel, Pydantic v2, aio-pika (backend) (002-ocr-template-validation)
- PostgreSQL 16+ (pg_vector), Redis 7, MinIO (dev) / OSS (prod) for file storage (002-ocr-template-validation)
- Python 3.12+ (后端), TypeScript 5.x (前端) + FastAPI, SQLModel, aio-pika, uv (后端) | React 18, Vite, TanStack Router/Query/Table, Shadcn/UI, Tailwind, Zustand, @dnd-kit, react-pdf (前端) (002-ocr-template-validation)
- PostgreSQL 16+ (pg_vector), Redis 7, MinIO/OSS (002-ocr-template-validation)

## Recent Changes
- 002-ocr-template-validation: Added TypeScript 5.x (frontend), Python 3.11+ (backend) + React 18, Vite, TanStack Router/Query/Table, Shadcn/UI, Tailwind CSS, Zustand (frontend); FastAPI, SQLModel, Pydantic v2, aio-pika (backend)
