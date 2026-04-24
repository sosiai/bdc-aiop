# 系统架构总览

## 文档定位

本文档只保留架构总览、核心原则与阅读入口。技术栈以仓库根目录 `CLAUDE.md` 为准；服务拆分、网络拓扑、技术决策与部署细节分别放在独立文档中，按需读取。

## 1. 架构概述

### 1.1 架构原则

- 模块职责清晰，平台层、档案处理、OCR 任务管理、院内 Worker 明确分层
- 服务间只允许通过 API 或 MQ 通信，禁止跨服务直接 `import`
- 适配单向网络：院内主动连接政务云，政务云不反向访问院内
- 支持异步处理与批量任务，满足千万级不动产文档治理场景
- 所有业务数据按区县隔离，应用层自动注入并过滤 `division_id`

## 2. 架构视图

### 2.1 高层结构

```text
用户端
  ↓ HTTPS
前端应用（React SPA）
  ↓ HTTP
政务云服务层
  ├─ main-api
  ├─ archive-api
  └─ ocr-api
  ↓
共享基础设施
  ├─ PostgreSQL
  ├─ Redis
  ├─ RabbitMQ
  └─ MinIO / OSS
  ↓
院内 OCR 层
  ├─ ocr-worker
  └─ GLM-OCR / PaddleOCR / 测绘院大模型
```

### 2.2 核心链路

1. 前端通过 API 与政务云服务交互。
2. `archive-api` 负责档案接入、预处理和对象存储。
3. `ocr-api` 负责 OCR 任务、模板与主数据管理。
4. `ocr-worker` 从 RabbitMQ 主动拉取任务，在院内调用 GLM-OCR / PaddleOCR / 测绘院大模型推理后回传结果。
5. `main-api` 承载认证、RBAC 与非 OCR 子系统。

## 3. 非功能约束

- 安全：JWT + RBAC + 区县数据隔离；敏感链路走 HTTPS；操作日志需支持审计
- 扩展：Worker 可水平扩展；档案类型、模板与解析器可增量扩展
- 运维：部署分为政务云与院内两套单元，开发环境与生产环境文档分离维护

## 4. 阅读入口

| 主题 | 文档 |
|------|------|
| 服务职责与主链路 | `docs/03-architecture/service-decomposition.md` |
| 网络拓扑与通信矩阵 | `docs/03-architecture/network-topology.md` |
| 技术决策与 ADR | `docs/03-architecture/tech-decisions.md` |
| 部署与环境 | `docs/08-deployment/deployment-guide.md` |
| 开发环境地址 | `docs/08-deployment/dev-environment.md` |
