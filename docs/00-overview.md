# BDC-AIOP 项目概述与里程碑

## 项目简介

**BDC-AIOP**（不动产智能运维平台）是一个面向不动产登记中心的智能化运维系统，专注于数据深度治理、OCR 智能识别、监控预警、工单管理、知识库等核心功能。

## 技术栈概览

- **后端**: FastAPI + SQLModel + Pydantic v2 + RabbitMQ
- **前端**: React 18 + Vite + TypeScript + Shadcn/UI + Tailwind
- **数据库**: PostgreSQL 16 + pg_vector + Redis
- **OCR**: Qwen2-VL via Ollama
- **部署**: Docker + Docker Compose

## 里程碑计划

### Phase 1: 项目初始化与架构搭建（已完成）
- [x] 克隆后端基础模板
- [x] 创建完整目录骨架
- [x] 创建根目录配置文件
- [x] 扩展开发环境 Compose 配置
- [x] 创建子服务局部文档
- [x] 验证开发环境（PostgreSQL/pgvector ✅, RabbitMQ ✅, MinIO ✅, Redis ✅）

### Phase 1.5: 数据模型设计（已完成 ✅）
- [x] 需求分析与实体提取（30个实体）
- [x] ERD 图设计（按服务分组：main-api/archive-api/ocr-api）
- [x] 共享枚举定义（15个枚举）
- [x] 完整字段定义（含索引、约束、注释）
- [x] 字段映射逻辑设计（两层优先级）
- [x] BBox 坐标系统设计（相对坐标 0-1）

**数据模型设计结论**:
| 服务 | 实体数量 | 核心表 |
|------|----------|--------|
| main-api | 15 | 用户、角色、权限、业务字段、档案类型、数据源 |
| archive-api | 4 | 档案批次、档案、档案文件、业务来源 |
| ocr-api | 11 | OCR模板、任务、结果、字段映射、验证记录 |
| **合计** | **30** | - |

**设计亮点**:
- 区县数据隔离：所有业务表含 `division_id` 字段
- 两层优先级：关键字优先级 + 档案类型优先级
- 版本管理：模板支持版本回滚（MAJOR/MINOR/PATCH）
- 历史归档：任务完成后自动归档到历史表

### Phase 2: Main-API 平台层开发
- [ ] JWT 认证模块
- [ ] RBAC 权限系统
- [ ] 用户管理
- [ ] 菜单管理

### Phase 3: Archive-API 档案服务
- [ ] 档案上传接口
- [ ] 文件预处理器
- [ ] MinIO/OSS 存储封装
- [ ] MQ 任务发布

### Phase 4: OCR-API 识别服务
- [ ] OCR 任务管理
- [ ] 模板管理
- [ ] 主数据管理
- [ ] 结果回写

### Phase 5: OCR-Worker 推理服务
- [ ] MQ 消费者实现
- [ ] Ollama 本地推理集成
- [ ] 证照解析器
- [ ] 结果回传机制

### Phase 6: 前端开发
- [ ] 平台框架搭建
- [ ] 认证与权限
- [ ] 数据治理模块
- [ ] 模板验证界面

### Phase 7: 测试与部署
- [ ] 单元测试覆盖
- [ ] 集成测试
- [ ] 政务云部署
- [ ] 院内 Worker 部署

## 项目文档索引

| 目录 | 内容 | 文档 |
|------|------|------|
| `docs/01-requirements/` | 需求分析文档 | [SRS](01-requirements/srs.md)、[已确认问题](01-requirements/confirmed-issues-summary.md) |
| `docs/02-design/` | 界面交互设计 | [模板验证界面](02-design/template-validation-ui.md)、[UI设计原则](02-design/ui-design-principles.md) |
| `docs/03-architecture/` | 架构设计 | [系统架构](03-architecture/system-architecture.md)、[网络拓扑](03-architecture/network-topology.md)、[技术决策](03-architecture/tech-decisions.md) |
| `docs/04-data-model/` | ERD、数据库约定 | [ER图](04-data-model/erd.md)、[表结构](04-data-model/table-spec.md)、[字段映射逻辑](04-data-model/field-mapping-logic.md) |
| `docs/05-api/` | 接口文档、权限矩阵 | [API概述](05-api/overview.md)、[权限矩阵](05-api/permission-matrix.md) |
| `docs/06-detail-design/` | OCR流程、MQ消息详细设计 | [OCR处理流程](06-detail-design/ocr-flow.md)、[MQ消息体](06-detail-design/mq-message-schema.md)、[字段映射引擎](06-detail-design/field-mapping-engine.md) |
| `docs/07-testing/` | 测试用例 | [测试计划](07-testing/test-plan.md) |
| `docs/08-deployment/` | 分环境部署运维手册 | [部署指南](08-deployment/deployment-guide.md) |

## 快速开始

```bash
# 启动开发环境
make dev-up

# 查看日志
make logs s=<service>

# 停止服务
make dev-down
```

## 服务访问地址

| 服务 | 地址 | 说明 | 状态 |
|------|------|------|------|
| PostgreSQL 16 + pgvector | `localhost:5432` | 数据库（默认用户 postgres/postgres） | ✅ 运行中 |
| RabbitMQ AMQP | `localhost:5672` | 消息队列 | ✅ 运行中 |
| RabbitMQ Management | http://localhost:15672 | MQ 管理界面（默认 guest/guest） | ✅ 运行中 |
| MinIO API | `localhost:9000` | 对象存储 API | ✅ 运行中 |
| MinIO Console | http://localhost:9001 | 存储管理界面（默认 minioadmin/minioadmin） | ✅ 运行中 |
| Redis | `localhost:6379` | 缓存服务 | ✅ 运行中 |
| Main-API (模板) | http://localhost:8000 | 后端 API 服务 | ⏳ 待配置 |
| Frontend (模板) | http://localhost:5173 | 前端开发服务器 | ⏳ 待配置 |
