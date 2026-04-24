# OCR 完整流程时序图

## 文档信息

| 项 | 内容 |
|---|---|
| **版本** | 1.0 |
| **创建时间** | 2026-03-23 |
| **文档类型** | 详细设计 - 时序图 |

---

## 1. 系统参与者

```mermaid
sequenceDiagram
    actor User as 数据治理人员
    participant FE as 前端
    participant MA as main-api
    participant AA as archive-api
    participant OA as ocr-api
    participant MQ as RabbitMQ
    participant OW as ocr-worker
    participant OCR as GLM-OCR / PaddleOCR / 测绘院大模型
    participant DB as PostgreSQL
    participant MinIO as MinIO
```

---

## 2. 档案导入流程

### 2.1 从数据源导入档案

```mermaid
sequenceDiagram
    actor User as 数据治理人员
    participant AA as archive-api
    participant DB as PostgreSQL
    participant DS as 外部数据源
    participant MinIO as MinIO

    User->>AA: POST /api/v1/dg/archive/batches/import
    Note over AA: 请求参数：<br/>- dataSourceId<br/>- sqlTemplateId<br/>- queryConditions

    AA->>DS: 执行 SQL 查询
    DS-->>AA: 返回档案元数据列表

    loop 处理每个档案
        AA->>DB: INSERT INTO bdc_archive_batch
        AA->>DB: INSERT INTO bdc_archive
        AA->>DB: INSERT INTO bdc_business_source
    end

    AA->>AA: 异步启动文件预处理
    Note over AA: 启动后台任务处理文件

    AA-->>User: 返回批次信息<br/>{batchId, totalCount, status: PROCESSING}

    loop 文件预处理（异步）
        AA->>DS: 获取原始文件
        DS-->>AA: 返回文件流
        AA->>AA: PDF 转图片 / 图片压缩
        AA->>MinIO: 上传处理后的文件
        MinIO-->>AA: 返回 fileUuid
        AA->>DB: UPDATE bdc_archive_file<br/>SET file_uuid = ?, status = COMPLETED
    end
```

### 2.2 文件上传流程

```mermaid
sequenceDiagram
    actor User as 数据治理人员
    participant FE as 前端
    participant AA as archive-api
    participant MinIO as MinIO
    participant DB as PostgreSQL

    User->>FE: 拖拽/选择文件
    FE->>FE: 文件校验<br/>(格式: JPG/PNG/PDF, 大小: ≤20MB)

    alt 校验通过
        FE->>AA: POST /api/v1/dg/archive/archives/upload<br/>Content-Type: multipart/form-data
        AA->>AA: 生成 archiveId
        AA->>MinIO: 上传文件
        MinIO-->>AA: 返回 fileUrl
        AA->>DB: INSERT INTO bdc_archive
        AA->>DB: INSERT INTO bdc_archive_file
        AA-->>FE: 返回 {archiveId, fileUrl}
        FE-->>User: 显示上传成功，预览文件
    else 校验失败
        FE-->>User: 显示错误提示<br/>(格式不支持/文件过大)
    end
```

---

## 3. OCR 任务提交流程

### 3.1 模板验证流程（单档案）

```mermaid
sequenceDiagram
    actor User as 数据治理人员
    participant FE as 前端
    participant OA as ocr-api
    participant MQ as RabbitMQ
    participant OW as ocr-worker
    participant OCR as GLM-OCR / PaddleOCR / 测绘院大模型
    participant DB as PostgreSQL
    participant MinIO as MinIO

    %% 阶段 1: 提交验证
    User->>FE: 点击"执行提取"
    FE->>FE: 组装请求参数<br/>- archiveId<br/>- templateId<br/>- modelId<br/>- prompts

    FE->>OA: POST /api/v1/dg/ocr/templates/{id}/validate
    OA->>DB: INSERT INTO bdc_template_validation<br/>(template_id, archive_id, status: PENDING)

    OA->>OA: 创建 OCR Task
    OA->>DB: INSERT INTO bdc_ocr_task<br/>(task_type: VALIDATION, status: PENDING)

    OA->>OA: 创建 OCR Subtask
    OA->>DB: INSERT INTO bdc_ocr_subtask<br/>(task_id, archive_id, status: PENDING)

    OA->>MQ: 发送消息到 ocr.priority.normal 队列
    Note over OA,MQ: 消息体：<br/>{subtaskId, taskId, archiveId,<br/>templateVersionId, queueName}

    OA-->>FE: 返回 {validationId, taskId}
    FE-->>User: 显示"任务已提交"<br/>开始轮询状态

    %% 阶段 2: Worker 处理
    MQ->>OW: 消费消息
    OW->>OW: 反序列化消息
    OW->>OW: ACK 确认收到

    OW->>DB: UPDATE bdc_ocr_subtask<br/>SET status = PROCESSING
    OW->>DB: UPDATE bdc_ocr_task<br/>SET status = PROCESSING, progress = 0

    OW->>MinIO: 下载图片
    MinIO-->>OW: 返回图片流

    OW->>OW: 图片预处理<br/>(调整尺寸、编码)

    OW->>OW: 构建提示词
    Note over OW: 组合 systemPrompt + userPrompt<br/>+ JSON Schema

    OW->>OCR: POST /api/v1/ocr/recognize
    Note over OW,OCR: 请求体：<br/>- image: base64<br/>- prompt: 提示词<br/>- provider: glm-ocr/paddleocr/ceyuan

    OCR->>OCR: 模型推理
    OCR-->>OW: 返回 JSON 结果<br/>{response, fields, bboxes}

    OW->>OW: 解析结果
    OW->>OW: 应用字段映射<br/>(按优先级取第一个有效值)

    loop 存储每个字段结果
        OW->>DB: INSERT INTO bdc_ocr_result<br/>(subtask_id, field_name, field_value,<br/>field_bbox, confidence)
    end

    OW->>MQ: 发布结果消息到 ocr.result 队列
    OW->>DB: UPDATE bdc_ocr_subtask<br/>SET status = COMPLETED,<br/>processing_time = ?

    %% 阶段 3: 结果回传
    MQ->>OA: 消费结果消息
    OA->>DB: UPDATE bdc_ocr_task<br/>SET progress = 100, status = COMPLETED
    OA->>DB: UPDATE bdc_template_validation<br/>SET status = SUCCESS,<br/>ocr_result_json = ?

    %% 阶段 4: 前端轮询
    loop 轮询状态 (每 700ms)
        FE->>OA: GET /api/v1/dg/ocr/validations/{id}
        OA->>DB: SELECT status, progress
        DB-->>OA: 返回状态
        OA-->>FE: 返回 {status, progress, result}

        alt status == SUCCESS
            FE-->>User: 显示识别结果
            FE->>FE: 停止轮询
        else status == FAILED
            FE-->>User: 显示错误信息
            FE->>FE: 停止轮询
        end
    end
```

### 3.2 批量任务提交流程

```mermaid
sequenceDiagram
    actor User as 数据治理人员
    participant FE as 前端
    participant OA as ocr-api
    participant MQ as RabbitMQ
    participant OW as ocr-worker
    participant DB as PostgreSQL

    User->>FE: 选择批次 + 模板
    FE->>OA: POST /api/v1/dg/ocr/tasks<br/>{batchId, templateId}

    OA->>DB: INSERT INTO bdc_ocr_task<br/>(task_type: BATCH, status: PENDING)

    OA->>DB: SELECT archives FROM bdc_archive<br/>WHERE batch_id = ?
    DB-->>OA: 返回档案列表

    loop 为每个档案创建子任务
        OA->>DB: INSERT INTO bdc_ocr_subtask<br/>(task_id, archive_id, status: PENDING)
        OA->>MQ: 发送消息到队列<br/>根据 archive_type_priority<br/>分配到不同优先级队列
    end

    OA-->>FE: 返回 {taskId, totalCount}
    FE-->>User: 显示"任务创建成功"<br/>共 N 个子任务

    %% Worker 并行处理
    par 高优先级队列
        MQ->>OW: 消费 high 队列消息
        OW->>OW: 处理...
        OW->>MQ: 发布结果
    and 普通优先级队列
        MQ->>OW: 消费 normal 队列消息
        OW->>OW: 处理...
        OW->>MQ: 发布结果
    and 低优先级队列
        MQ->>OW: 消费 low 队列消息
        OW->>OW: 处理...
        OW->>MQ: 发布结果
    end

    %% 进度更新
    loop 每个子任务完成
        MQ->>OA: 消费结果消息
        OA->>DB: UPDATE bdc_ocr_task<br/>SET completed_count += 1<br/>progress = completed/total * 100
    end
```

---

## 4. 模板管理流程

### 4.1 创建模板

```mermaid
sequenceDiagram
    actor User as 数据治理人员
    participant FE as 前端
    participant OA as ocr-api
    participant MA as main-api
    participant DB as PostgreSQL

    User->>FE: 配置模板信息
    Note over FE: - 选择档案类型<br/>- 配置字段映射<br/>- 设置模型和提示词

    FE->>FE: 生成 JSON Schema

    User->>FE: 点击"保存"
    FE->>OA: POST /api/v1/dg/ocr/templates
    Note over FE,OA: 请求体：<br/>{name, archiveType, modelId,<br/>systemPrompt, userPrompt,<br/>fieldMappings, outputSchema}

    OA->>OA: 验证字段映射<br/>(至少一个业务字段)

    OA->>DB: INSERT INTO bdc_ocr_template<br/>{template基础信息}

    OA->>OA: 创建初始版本 v1.0
    OA->>DB: INSERT INTO bdc_template_version<br/>{version: 1, changeType: MAJOR}

    loop 存储字段映射
        OA->>DB: INSERT INTO bdc_template_field<br/>{versionId, businessFieldId,<br/>fieldPriority, archiveTypePriority}

        loop 存储 OCR 字段
            OA->>DB: INSERT INTO bdc_ocr_return_field<br/>{templateFieldId, label,<br/>jsonKey, priority}
        end
    end

    OA-->>FE: 返回 {templateId, version: 1.0}
    FE-->>User: 显示"保存成功"
```

### 4.2 更新模板

```mermaid
sequenceDiagram
    actor User as 数据治理人员
    participant FE as 前端
    participant OA as ocr-api
    participant DB as PostgreSQL

    User->>FE: 修改模板配置
    User->>FE: 点击"保存"

    FE->>OA: PUT /api/v1/dg/ocr/templates/{id}
    Note over FE,OA: 请求体包含变更说明

    OA->>DB: 比较新旧配置<br/>判断变更类型<br/>(MAJOR/MINOR/PATCH)

    alt 字段增删 (MAJOR)
        OA->>DB: 新版本号 +1.0.0
    else 配置调整 (MINOR)
        OA->>DB: 新版本号 +0.1.0
    else 参数微调 (PATCH)
        OA->>DB: 新版本号 +0.0.1
    end

    OA->>DB: INSERT INTO bdc_template_version<br/>保存新版本快照

    OA->>DB: 更新/插入字段映射
    OA->>DB: UPDATE bdc_ocr_template<br/>SET current_version = ?

    OA-->>FE: 返回新版本号
    FE-->>User: 显示"更新成功"
```

### 4.3 发布模板

```mermaid
sequenceDiagram
    actor User as 数据治理人员
    participant FE as 前端
    participant OA as ocr-api
    participant DB as PostgreSQL

    User->>FE: 点击"发布"（草稿 -> 正式）
    FE->>OA: POST /api/v1/dg/ocr/templates/{id}/publish

    OA->>DB: SELECT current_version
    OA->>DB: UPDATE bdc_template_version<br/>SET is_active = true<br/>WHERE template_id = ? AND version = ?

    alt 已有正式版本
        OA->>DB: UPDATE bdc_template_version<br/>SET is_active = false<br/>WHERE version != current
    end

    OA->>DB: UPDATE bdc_ocr_template<br/>SET status = OFFICIAL

    OA-->>FE: 返回发布结果
    FE-->>User: 显示"发布成功"
```

---

## 5. 字段优先级处理流程

### 5.1 两层优先级处理

```mermaid
sequenceDiagram
    participant OW as ocr-worker
    participant FM as FieldMapper
    participant DB as PostgreSQL

    OW->>OW: 获取 OCR 原始结果<br/>{rawFields: [{label, value, confidence}]}

    OW->>FM: 调用字段映射
    Note over OW,FM: 输入：<br/>- rawFields<br/>- templateFieldConfig

    %% 第一层：档案类型优先级
    FM->>FM: 按 archive_type_priority 排序
    Note over FM: 优先使用高优先级<br/>档案类型的字段

    %% 第二层：关键字优先级
    loop 每个业务字段
        FM->>FM: 按 field_priority 排序 OCR 字段

        loop 按优先级遍历 OCR 字段
            alt 找到非空值
                FM->>FM: 选择该值
                FM->>FM: break
            end
        end
    end

    FM->>FM: 检测字段冲突
    alt 同一业务字段有多个来源
        FM->>DB: INSERT INTO bdc_field_conflict<br/>记录冲突信息
    end

    FM-->>OW: 返回 mappedResults<br/>{fieldName, fieldValue, sourceOcrField}

    loop 保存结果
        OW->>DB: INSERT INTO bdc_ocr_result
    end
```

---

## 6. 任务管理流程

### 6.1 暂停任务

```mermaid
sequenceDiagram
    actor User as 数据治理人员
    participant FE as 前端
    participant OA as ocr-api
    participant MQ as RabbitMQ
    participant DB as PostgreSQL

    User->>FE: 点击"暂停任务"
    FE->>OA: POST /api/v1/dg/ocr/tasks/{id}/pause

    OA->>DB: UPDATE bdc_ocr_task<br/>SET status = PAUSED

    OA->>DB: SELECT pending_subtasks
    loop 每个待处理子任务
        OA->>MQ: 从队列中移除消息
    end

    OA-->>FE: 返回暂停成功
    FE-->>User: 显示"任务已暂停"
```

### 6.2 恢复任务

```mermaid
sequenceDiagram
    actor User as 数据治理人员
    participant FE as 前端
    participant OA as ocr-api
    participant MQ as RabbitMQ
    participant DB as PostgreSQL

    User->>FE: 点击"恢复任务"
    FE->>OA: POST /api/v1/dg/ocr/tasks/{id}/resume

    OA->>DB: SELECT paused_subtasks
    loop 每个暂停子任务
        OA->>DB: UPDATE bdc_ocr_subtask<br/>SET status = PENDING
        OA->>MQ: 重新发送消息到队列
    end

    OA->>DB: UPDATE bdc_ocr_task<br/>SET status = PROCESSING

    OA-->>FE: 返回恢复成功
    FE-->>User: 显示"任务已恢复"
```

### 6.3 取消任务

```mermaid
sequenceDiagram
    actor User as 数据治理人员
    participant FE as 前端
    participant OA as ocr-api
    participant MQ as RabbitMQ
    participant OW as ocr-worker
    participant DB as PostgreSQL

    User->>FE: 点击"取消任务"
    FE->>OA: POST /api/v1/dg/ocr/tasks/{id}/cancel

    OA->>DB: SELECT running_subtasks
    loop 每个进行中子任务
        OA->>OW: 发送取消信号<br/>(通过 MQ 广播)
        OW->>OW: 中断当前识别
        OW->>DB: UPDATE bdc_ocr_subtask<br/>SET status = CANCELLED
    end

    OA->>DB: SELECT pending_subtasks
    loop 每个待处理子任务
        OA->>MQ: 从队列中移除消息
        OA->>DB: UPDATE bdc_ocr_subtask<br/>SET status = CANCELLED
    end

    OA->>DB: UPDATE bdc_ocr_task<br/>SET status = CANCELLED

    OA-->>FE: 返回取消成功
    FE-->>User: 显示"任务已取消"
```

---

## 7. 满意度反馈流程

```mermaid
sequenceDiagram
    actor User as 数据治理人员
    participant FE as 前端
    participant OA as ocr-api
    participant DB as PostgreSQL

    User->>FE: 查看识别结果
    User->>FE: 选择满意度评分<br/>satisfied/neutral/unsatisfied

    opt 输入反馈意见
        User->>FE: 填写修改意见
    end

    User->>FE: 点击"提交反馈"
    FE->>OA: POST /api/v1/dg/ocr/validations/{id}/feedback
    Note over FE,OA: 请求体：<br/>{satisfactionRating, satisfactionFeedback}

    OA->>DB: UPDATE bdc_template_validation<br/>SET satisfaction_rating = ?,<br/>satisfaction_feedback = ?

    alt 反馈为不满意
        OA->>OA: 触发优化建议
        Note over OA: 可记录用于<br/>后续模板优化
    end

    OA-->>FE: 返回提交成功
    FE-->>User: 显示"反馈已提交"
```

---

## 8. 错误处理流程

### 8.1 识别失败重试

```mermaid
sequenceDiagram
    participant OW as ocr-worker
    participant OCR as GLM-OCR / PaddleOCR / 测绘院大模型
    participant MQ as RabbitMQ
    participant DB as PostgreSQL

    OW->>Ollama: POST /api/generate
    Ollama-->>OW: 返回错误<br/>(超时/模型错误)

    OW->>OW: 捕获异常
    OW->>DB: UPDATE bdc_ocr_subtask<br/>SET retry_count += 1

    alt retry_count < MAX_RETRY (3次)
        OW->>OW: 指数退避等待<br/>wait 2^retry_count seconds
        OW->>Ollama: 重试请求
    else 超过最大重试
        OW->>DB: UPDATE bdc_ocr_subtask<br/>SET status = FAILED,<br/>error_message = ?
        OW->>MQ: 发布失败结果
        Note over OW,MQ: 进入死信队列处理
    end
```

### 8.2 Worker 健康监控

```mermaid
sequenceDiagram
    participant OW as ocr-worker
    participant MQ as RabbitMQ
    participant OA as ocr-api

    loop 每 30 秒
        OW->>OW: 检查自身状态
        OW->>MQ: 发送心跳消息<br/>队列: ocr.worker.health
        Note over OW,MQ: 消息内容：<br/>{workerId, status, load,<br/>processedCount, timestamp}
    end

    MQ->>OA: 消费心跳消息
    OA->>OA: 更新 Worker 状态表

    alt Worker 超过 90 秒无心跳
        OA->>OA: 标记 Worker 离线
        OA->>OA: 将其任务重新分配
    end
```

---

## 9. 数据归档流程

```mermaid
sequenceDiagram
    participant Scheduler as 定时任务
    participant OA as ocr-api
    participant DB as PostgreSQL

    loop 每日凌晨 2:00
        Scheduler->>OA: 触发归档任务
        OA->>DB: SELECT completed_tasks<br/>WHERE created_at < NOW() - INTERVAL '30 days'

        loop 每个待归档任务
            OA->>DB: INSERT INTO bdc_ocr_task_his
            OA->>DB: INSERT INTO bdc_ocr_subtask_his
            OA->>DB: DELETE FROM bdc_ocr_subtask
            OA->>DB: DELETE FROM bdc_ocr_task
        end

        OA->>Scheduler: 返回归档统计<br/>{archivedCount}
    end
```

---

## 10. 相关文档

| 文档 | 路径 |
|------|------|
| API 接口文档 | `docs/05-api/data-governance-api.md` |
| 权限矩阵 | `docs/05-api/permission-matrix.md` |
| MQ 消息体设计 | `docs/06-detail-design/mq-message-schema.md` |
| 字段映射引擎 | `docs/06-detail-design/field-mapping-engine.md` |
| 数据模型 | `docs/04-data-model/entity-analysis.md` |

---

**文档版本**: 1.0
**创建时间**: 2026-03-23
