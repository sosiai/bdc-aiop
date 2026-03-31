# MQ 消息体设计

## 文档信息

| 项 | 内容 |
|---|---|
| **版本** | 2.0 |
| **创建时间** | 2026-03-22 |
| **更新时间** | 2026-03-31 |

---

## 1. 队列设计

### 1.1 队列命名规范

```
Exchange: bdc_ocr.{archive_type}.exchange
Queue: bdc_ocr.{archive_type}.queue
Routing Key: bdc_ocr.{archive_type}.routing
```

### 1.2 队列列表

| 队列名称 | 用途 | TTL | 说明 |
|----------|------|-----|------|
| `ocr.priority.high` | 高优先级任务 | 24h | 紧急任务 |
| `ocr.priority.normal` | 普通任务 | 24h | 默认 |
| `ocr.priority.low` | 低优先级任务 | 24h | 后台处理 |
| `ocr.result` | 结果回传 | 1h | Worker 回传结果 |
| `ocr.worker.health` | Worker 心跳 | - | 健康状态上报 |
| `ocr.dlq` | 死信队列 | - | 失败消息 |

---

## 2. 消息格式

### 2.1 OCR 任务消息 (TaskMessage)

```json
{
  "message_id": "uuid",
  "message_type": "TASK",
  "priority": "HIGH",
  "timestamp": "2026-03-22T10:00:00Z",
  "payload": {
    "task_id": 123,
    "subtask_id": 456,
    "division_id": 1,
    "archive_id": 789,
    "archive_type": "MAINTENANCE_CONTRACT",
    "imgno": 1001,
    "img_type": "CONTRACT",
    "img_uuids": ["uuid1", "uuid2"],
    "file_paths": ["minio://bucket/path/to/file.jpg"],

    "model_provider": "ollama",

    "ollama_config": {
      "model_name": "qwen2-vl",
      "system_prompt": "你是 OCR 识别专家...",
      "user_prompt": "提取以下字段...",
      "timeout": 120
    },

    "ocr_flow_config": {
      "api_url": "http://ocr-flow-service/flow/execute",
      "bearer_token": "xxx",
      "flow_id": "contract_ocr_flow_v1",
      "system_env": {
        "appId": "bdc_app",
        "tenantId": "tenant_001",
        "systemId": "archive_system"
      },
      "timeout": 60,
      "max_retries": 3,
      "retry_delay": 2,
      "heartbeat_enabled": true,
      "heartbeat_url": "http://ocr-flow-service/health"
    },

    "rate_limit": {
      "batch_size": 10,
      "enable_concurrent_push": false,
      "concurrent_workers": 5
    }
  }
}
```

#### payload 字段说明

| 字段 | 类型 | 说明 |
|------|------|------|
| task_id | int | 主任务 ID |
| subtask_id | int | 子任务 ID |
| division_id | int | 区县 ID |
| archive_id | int | 档案 ID |
| archive_type | string | 档案类型 |
| imgno | int | 图像编号（file_id） |
| img_type | string | OCR 图像类型 |
| img_uuids | List[str] | 图片 UUID 列表 |
| file_paths | List[str] | MinIO 文件路径列表 |
| model_provider | string | OCR 提供者：`ollama` 或 `internal` |

#### ollama_config 字段说明（model_provider=ollama 时使用）

| 字段 | 类型 | 说明 |
|------|------|------|
| model_name | string | 模型名称（如 `qwen2-vl`） |
| system_prompt | string | 系统提示词 |
| user_prompt | string | 用户提示词（含字段提取指令） |
| timeout | int | 请求超时（秒） |

#### ocr_flow_config 字段说明（model_provider=internal 时使用）

| 字段 | 类型 | 说明 |
|------|------|------|
| api_url | string | OCR 流程 API 地址 |
| bearer_token | string | 认证 Bearer Token |
| flow_id | string | 流程 ID |
| system_env | dict | 系统环境变量（appId、tenantId、systemId 等） |
| timeout | int | 单次请求超时时间（秒），默认 60 |
| max_retries | int | 最大重试次数，默认 3 |
| retry_delay | int | 重试延迟（秒），默认 2 |
| heartbeat_enabled | bool | 是否启用心跳保活 |
| heartbeat_url | string | 心跳 URL |

#### rate_limit 字段说明

| 字段 | 类型 | 说明 |
|------|------|------|
| batch_size | int | 批量大小 |
| enable_concurrent_push | bool | 是否启用并发推送 |
| concurrent_workers | int | 并发工作数 |

### 2.2 OCR 结果消息 (ResultMessage)

```json
{
  "message_id": "uuid",
  "message_type": "RESULT",
  "timestamp": "2026-03-22T10:01:00Z",
  "payload": {
    "subtask_id": 456,
    "task_id": 123,
    "status": "SUCCESS",
    "ocr_result_json": {
      "registration_date": "2024-01-10",
      "transaction_price": 5800000
    },
    "processing_time_ms": 15230,
    "error_message": null
  }
}
```

### 2.3 Worker 心跳消息 (HealthMessage)

```json
{
  "message_id": "uuid",
  "message_type": "HEALTH",
  "timestamp": "2026-03-22T10:00:30Z",
  "payload": {
    "worker_id": "worker-001",
    "status": "IDLE",
    "current_load": 0,
    "max_load": 10,
    "queues": ["ocr.priority.high", "ocr.priority.normal"],
    "uptime_seconds": 3600
  }
}
```

### 2.4 死信消息 (DLQMessage)

```json
{
  "message_id": "uuid",
  "message_type": "DLQ",
  "timestamp": "2026-03-22T10:02:00Z",
  "original_queue": "ocr.priority.normal",
  "original_message_id": "uuid",
  "error_code": "TIMEOUT",
  "error_message": "Ollama API timeout after 60s",
  "retry_count": 3,
  "payload": { ... }
}
```

---

## 3. 消息头

### 3.1 公共头

| 字段 | 类型 | 说明 |
|------|------|------|
| message_id | UUID | 消息唯一标识 |
| message_type | String | 消息类型 |
| timestamp | DateTime | 时间戳 |
| version | String | 消息格式版本 |

### 3.2 任务消息头

| 字段 | 类型 | 说明 |
|------|------|------|
| priority | Enum | HIGH/NORMAL/LOW |
| retry_count | Integer | 重试次数 |
| max_retries | Integer | 最大重试次数 |
| dead_letter_exchange | String | 死信交换机 |

---

## 4. 消费者配置

### 4.1 Worker 消费者

```yaml
consumers:
  - queue: ocr.priority.high
    prefetch_count: 1
    concurrency: 2

  - queue: ocr.priority.normal
    prefetch_count: 5
    concurrency: 5

  - queue: ocr.priority.low
    prefetch_count: 10
    concurrency: 3
```

### 4.2 限速配置

| 档案类型 | 限速 |
|----------|------|
| 买卖合同 | 6/分钟 |
| 登记申请书 | 30/分钟 |
| 其他 | 可配置 |

---

## 5. OCR 调用模式

Worker 支持两种 OCR 调用模式，通过 `model_provider` 字段区分：

| model_provider | 使用的配置 | Worker 行为 |
|----------------|------------|-------------|
| `ollama` | `ollama_config` | 调用 OllamaClient（本地 Ollama 服务） |
| `internal` | `ocr_flow_config` | 调用 HttpOCRClient（外部 OCR Flow API） |

### 5.1 Ollama 模式

直接调用本地 Ollama 多模态模型，适用于内部部署场景。

请求格式：
```json
{
  "model": "qwen2-vl",
  "messages": [
    {"role": "system", "content": "你是 OCR 识别专家..."},
    {"role": "user", "content": "提取以下字段...", "images": ["base64..."]}
  ],
  "stream": false
}
```

### 5.2 OCR Flow 模式

调用外部 OCR 流程编排 HTTP 接口，适用于对接政务云 OCR 能力。

请求格式：
```json
{
  "flowId": "contract_ocr_flow_v1",
  "context": {
    "imgUuid": "uuid",
    "imgType": "CONTRACT",
    "CONTRACT": ["minio://bucket/path/to/file.jpg"]
  }
}
```

请求头：
```
Authorization: Bearer {bearer_token}
Content-Type: application/json
systemEnv: {"appId":"bdc_app","tenantId":"tenant_001","systemId":"archive_system"}
```

---

## 6. 相关文档

| 文档 | 路径 |
|------|------|
| OCR 处理流程 | `docs/06-detail-design/ocr-flow.md` |
| 技术决策 | `docs/03-architecture/tech-decisions.md` |

---

**文档版本**: 2.0
**更新时间**: 2026-03-31
