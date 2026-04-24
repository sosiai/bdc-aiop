# 网络拓扑总览

## 文档定位

本文档只保留单向网络约束、关键通信路径与通信矩阵。部署资源、运行手册与环境地址请转到部署文档按需读取。

## 1. 拓扑概述

### 1.1 高层网络结构

```text
政务云（公网）
  ├─ Browser / Frontend
  ├─ main-api
  ├─ archive-api
  ├─ ocr-api
  ├─ PostgreSQL / Redis
  ├─ RabbitMQ
  └─ MinIO / OSS
          ↑
          │ 院内 → 政务云（单向可达）
          │
院内服务器（内网）
  ├─ ocr-worker
  └─ GLM-OCR / PaddleOCR / 测绘院大模型
```

### 1.2 单向网络限制

| 方向 | 状态 | 说明 |
|------|------|------|
| 院内 → 政务云 | ✅ 可达 | `ocr-worker` 主动拉取任务、回传结果、上报心跳 |
| 政务云 → 院内 | ❌ 不可达 | 受 NAT 与院内网络限制，云端不直接访问院内服务 |

## 2. 关键设计约束

- `ocr-worker` 必须采用主动连接模式，不能依赖政务云回调到院内
- OCR 任务通过 RabbitMQ 从政务云分发到院内
- OCR 结果与健康状态由院内主动回传到政务云
- 涉及消费、回传、重试、心跳协议的变更，需要同步检查 MQ 与 Worker 设计文档

## 3. 服务通信矩阵

| 源 | 目标 | 协议 | 端口 | 说明 |
|---|------|------|------|------|
| Browser | Main-API | HTTPS | 443 | 平台访问 |
| Browser | Archive-API | HTTPS | 443 | 档案操作 |
| Browser | OCR-API | HTTPS | 443 | OCR 管理 |
| Main-API | PostgreSQL | TCP | 5432 | 数据库 |
| Main-API | Redis | TCP | 6379 | 缓存 |
| Archive-API | MinIO/OSS | S3 / HTTP | 9000 | 文件存储 |
| Archive-API | RabbitMQ | AMQP | 5672 | 发布任务消息 |
| OCR-API | RabbitMQ | AMQP | 5672 | 分发 OCR 任务 |
| OCR-Worker | RabbitMQ | AMQP | 5672 | 主动拉取任务 |
| OCR-Worker | Ollama | HTTP | 11434 | 本地模型推理 |

## 4. 阅读入口

| 主题 | 文档 |
|------|------|
| 架构总览 | `docs/03-architecture/system-architecture.md` |
| 服务职责与主链路 | `docs/03-architecture/service-decomposition.md` |
| 技术决策 | `docs/03-architecture/tech-decisions.md` |
| 部署与资源规划 | `docs/08-deployment/deployment-guide.md` |
| 开发环境地址 | `docs/08-deployment/dev-environment.md` |
