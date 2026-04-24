# 服务拆分与主链路

## 1. 服务拆分

### 1.1 Main API（政务云）

**职责**:
- 平台认证
- RBAC 权限管理
- 非 OCR 子系统，例如监控预警、工单、知识库、主机管理、数据处理、流程编排、效率工具

**边界**:
- 不承载 OCR 任务分发与结果回写
- 只通过 API 向前端提供平台层能力

### 1.2 Archive API（政务云）

**职责**:
- 档案接入
- 文件预处理
- 对象存储交互
- 发布 OCR 任务

**边界**:
- 负责文件处理与消息发布，不承担 OCR 识别逻辑
- 文件统一写入 MinIO/OSS，不直接落业务文件到本地目录

### 1.3 OCR API（政务云）

**职责**:
- OCR 任务管理
- 模板管理
- 主数据管理
- 结果回写

**边界**:
- 只处理 OCR 域逻辑，不承载平台认证与 RBAC
- 关注任务状态流转、结果回写幂等与重试语义

### 1.4 OCR Worker（院内）

**职责**:
- 消费 RabbitMQ OCR 任务
- 调用 GLM-OCR / PaddleOCR / 测绘院大模型 推理
- 回传结果与健康状态

**边界**:
- 按单向网络约束主动访问政务云能力
- 不承载云端业务接口

## 2. 主链路

### 2.1 档案处理链路

```text
档案数据源
  → archive-api
  → 对象存储（MinIO / OSS）
  → ocr-api 创建任务
  → RabbitMQ
  → ocr-worker
  → GLM-OCR / PaddleOCR / 测绘院大模型
  → ocr-api 回写结果
  → 前端查询与展示
```

### 2.2 分阶段说明

1. **档案接入阶段**
   - `archive-api` 获取档案、执行预处理并上传对象存储。
2. **任务创建阶段**
   - `ocr-api` 根据模板与档案类型生成任务及子任务。
3. **异步处理阶段**
   - `ocr-worker` 主动从 RabbitMQ 拉取任务并调用本地模型推理。
4. **结果回写阶段**
   - `ocr-worker` 回传识别结果，`ocr-api` 更新任务状态并保存结构化结果。

## 3. 部署视角

### 3.1 政务云部署单元

- `main-api`
- `archive-api`
- `ocr-api`
- PostgreSQL
- Redis
- RabbitMQ
- MinIO / OSS 接入层

### 3.2 院内部署单元

- `ocr-worker`
- Ollama

## 4. 相关文档

- 系统架构总览：`docs/03-architecture/system-architecture.md`
- 网络拓扑：`docs/03-architecture/network-topology.md`
- 技术决策：`docs/03-architecture/tech-decisions.md`
