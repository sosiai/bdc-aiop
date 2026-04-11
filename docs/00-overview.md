# BDC-AIOP 项目总览

## 项目简介

**BDC-AIOP**（不动产智能运维平台）是一个面向不动产登记中心的智能化运维系统，专注于数据深度治理、OCR 智能识别、监控预警、工单管理、知识库等核心功能。

## 技术栈入口

完整技术栈以仓库根目录 `CLAUDE.md` 为准；架构分层说明见 `docs/03-architecture/system-architecture.md`。

## 补充入口

- 路线图与阶段状态：[`00-roadmap.md`](00-roadmap.md)
- 开发环境与快速开始：[`08-deployment/dev-environment.md`](08-deployment/dev-environment.md)

## 项目文档索引

| 目录 | 内容 | 文档 |
|------|------|------|
| `docs/01-requirements/` | 需求分析文档 | [SRS](01-requirements/srs.md)、[已确认问题](01-requirements/confirmed-issues-summary.md) |
| `docs/02-design/` | 界面交互设计 | [模板验证界面](02-design/template-validation-ui.md)、[UI设计原则](02-design/ui-design-principles.md) |
| `docs/03-architecture/` | 架构设计 | [系统架构](03-architecture/system-architecture.md)、[服务拆分](03-architecture/service-decomposition.md)、[网络拓扑](03-architecture/network-topology.md)、[技术决策](03-architecture/tech-decisions.md) |
| `docs/04-data-model/` | ERD、数据库约定 | [ER图](04-data-model/erd.md)、[表结构](04-data-model/table-spec.md)、[字段映射逻辑](04-data-model/field-mapping-logic.md) |
| `docs/05-api/` | 接口文档、权限矩阵 | [API概述](05-api/overview.md)、[权限矩阵](05-api/permission-matrix.md) |
| `docs/06-detail-design/` | OCR流程、MQ消息详细设计 | [OCR处理流程](06-detail-design/ocr-flow.md)、[MQ消息体](06-detail-design/mq-message-schema.md)、[字段映射引擎](06-detail-design/field-mapping-engine.md) |
| `docs/07-testing/` | 测试用例 | [测试计划](07-testing/test-plan.md) |
| `docs/08-deployment/` | 分环境部署运维手册 | [部署指南](08-deployment/deployment-guide.md)、[开发环境](08-deployment/dev-environment.md) |
