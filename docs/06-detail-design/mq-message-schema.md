# MQ 消息体设计

## 文档信息

| 项 | 内容 |
|---|---|
| **版本** | 1.0 |
| **创建时间** | 2026-03-22 |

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
    "file_uuids": ["uuid1", "uuid2"],
    "template_version_id": 100,
    "output_schema": {
      "type": "object",
      "properties": {
        "registration_date": {
          "type": "string",
          "description": "登记时间"
        }
      }
    },
    "system_prompt": "你是 OCR 识别专家...",
    "user_prompt": "提取以下字段..."
  }
}
```

### 2.2 OCR 结果消息 (ResultMessage)

```json
{
  "message_id": "uuid",
  "message_type": "RESULT",
  "timestamp": "2026-03-22T10:01:00Z",
  "payload": {
    "subtask_id": 456,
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

## 5. 相关文档

| 文档 | 路径 |
|------|------|
| OCR 处理流程 | `docs/06-detail-design/ocr-flow.md` |
| 技术决策 | `docs/03-architecture/tech-decisions.md` |

---

**文档版本**: 1.0
**创建时间**: 2026-03-22
