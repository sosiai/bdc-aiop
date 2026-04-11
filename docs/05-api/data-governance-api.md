# 数据治理模块 API 接口文档

## 文档信息

| 项 | 内容 |
|---|---|
| **版本** | 1.0 |
| **创建时间** | 2026-03-23 |
| **模块** | 数据治理 (Data Governance) |
| **子模块** | OCR、模板、档案、字段 |

---

## 1. 接口概述

### 1.1 服务分布

| 服务 | 前缀 | 职责 |
|------|------|------|
| main-api | `/api/v1/dg` | 业务字段、档案类型、数据源、提示词模板 |
| archive-api | `/api/v1/dg/archive` | 档案、档案批次、文件上传 |
| ocr-api | `/api/v1/dg/ocr` | OCR 模板、任务、结果、验证 |

### 1.2 通用响应格式

```typescript
interface ApiResponse<T> {
  success: boolean
  data: T
  message?: string
  code: number
}
```

### 1.3 分页参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| page | integer | 否 | 页码，默认 1 |
| pageSize | integer | 否 | 每页条数，默认 20，最大 100 |

### 1.4 分页响应

```typescript
interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  pageSize: number
  totalPages: number
}
```

---

## 2. 业务字段 API (main-api)

### 2.1 获取业务字段列表

```yaml
GET /api/v1/dg/business-fields

Query Parameters:
  divisionId: string      # 区县ID（可选，不传则查询公共字段）
  fieldType: string       # 字段类型过滤：text|number|date|enum|boolean
  search: string          # 关键字搜索（字段名称）
  page: integer
  pageSize: integer

Response 200:
  data: PaginatedResponse<BusinessField>
```

### 2.2 获取业务字段详情

```yaml
GET /api/v1/dg/business-fields/{id}

Response 200:
  data: BusinessField
```

### 2.3 创建业务字段

```yaml
POST /api/v1/dg/business-fields

Request Body:
  name: string            # 字段名称
  code: string            # 字段编码（唯一）
  fieldType: string       # text|number|date|enum|boolean
  description: string     # 字段描述
  enumValues: string[]    # 枚举值（type=enum时）
  isPublic: boolean       # 是否公共字段

Response 201:
  data: BusinessField
```

### 2.4 更新业务字段

```yaml
PUT /api/v1/dg/business-fields/{id}

Request Body:
  name: string
  description: string
  enumValues: string[]
  isPublic: boolean

Response 200:
  data: BusinessField
```

### 2.5 删除业务字段

```yaml
DELETE /api/v1/dg/business-fields/{id}

Response 204
```

---

## 3. 档案类型 API (main-api)

### 3.1 获取档案类型列表

```yaml
GET /api/v1/dg/archive-types

Query Parameters:
  divisionId: string
  search: string          # 类型名称模糊搜索

Response 200:
  data: ArchiveType[]
```

### 3.2 获取档案类型详情

```yaml
GET /api/v1/dg/archive-types/{id}

Response 200:
  data: ArchiveType
```

---

## 4. OCR 模型 API (main-api)

### 4.1 获取可用 OCR 模型列表

```yaml
GET /api/v1/dg/ocr-models

Response 200:
  data: OCRModel[]

  OCRModel:
    id: string
    name: string
    provider: internal|ollama|custom
    isActive: boolean
```

---

## 5. 档案 API (archive-api)

### 5.1 获取档案批次列表

```yaml
GET /api/v1/dg/archive/batches

Query Parameters:
  divisionId: string
  dataSourceId: string

Response 200:
  data: ArchiveBatch[]
```

### 5.2 获取档案列表

```yaml
GET /api/v1/dg/archive/archives

Query Parameters:
  divisionId: string      # 必填
  batchId: string         # 批次ID
  archiveType: string     # 档案类型
  businessId: string      # 业务号（模糊搜索）
  page: integer
  pageSize: integer

Response 200:
  data: PaginatedResponse<Archive>
```

### 5.3 获取档案详情

```yaml
GET /api/v1/dg/archive/archives/{id}

Response 200:
  data: Archive
```

### 5.4 获取档案文件列表

```yaml
GET /api/v1/dg/archive/archives/{id}/files

Response 200:
  data: ArchiveFile[]

  ArchiveFile:
    id: string
    fileUuid: string
    fileName: string
    pageNumber: integer
    fileUrl: string
```

### 5.5 上传档案文件

```yaml
POST /api/v1/dg/archive/archives/upload

Content-Type: multipart/form-data

Request Body:
  file: File              # 支持 JPG/PNG/PDF，最大 20MB
  archiveType: string     # 档案类型（必填）
  divisionId: string      # 区县ID

Response 201:
  data:
    archiveId: string
    fileUuid: string
    fileUrl: string
```

### 5.6 获取文件下载链接

```yaml
GET /api/v1/dg/archive/files/{fileUuid}/download

Response 200:
  data:
    downloadUrl: string   # 预签名URL，有效期1小时
    expiresAt: string     # ISO 8601 格式
```

---

## 6. OCR 模板 API (ocr-api)

### 6.1 获取模板列表

```yaml
GET /api/v1/dg/ocr/templates

Query Parameters:
  divisionId: string
  archiveType: string     # 档案类型过滤
  status: draft|official  # 状态过滤
  search: string          # 模板名称搜索
  page: integer
  pageSize: integer

Response 200:
  data: PaginatedResponse<OCRTemplate>
```

### 6.2 获取模板详情

```yaml
GET /api/v1/dg/ocr/templates/{id}

Response 200:
  data: OCRTemplate

  OCRTemplate:
    id: string
    name: string
    archiveType: string
    status: draft|official
    outputSchema: object    # JSON Schema
    currentVersion: integer
    fieldMappings: FieldMapping[]
    createdAt: string
    updatedAt: string
```

### 6.3 创建模板

```yaml
POST /api/v1/dg/ocr/templates

Request Body:
  name: string
  archiveType: string
  ocrModelId: string
  systemPrompt: string
  userPrompt: string
  outputSchema: object

Response 201:
  data: OCRTemplate
```

### 6.4 更新模板

```yaml
PUT /api/v1/dg/ocr/templates/{id}

Request Body:
  name: string
  systemPrompt: string
  userPrompt: string

Response 200:
  data: OCRTemplate
```

### 6.5 删除模板

```yaml
DELETE /api/v1/dg/ocr/templates/{id}

Response 204
```

### 6.6 发布模板（草稿 -> 正式）

```yaml
POST /api/v1/dg/ocr/templates/{id}/publish

Request Body:
  changeDescription: string  # 变更说明

Response 200:
  data: OCRTemplate
```

---

## 7. 模板字段配置 API (ocr-api)

### 7.1 获取字段映射列表

```yaml
GET /api/v1/dg/ocr/templates/{templateId}/fields

Response 200:
  data: FieldMapping[]

  FieldMapping:
    id: string
    businessFieldId: string
    businessFieldName: string
    businessFieldType: string
    ocrFields: OCRReturnField[]
    fieldPriority: integer      # 关键字优先级
    archiveTypePriority: integer # 档案类型优先级
```

### 7.2 添加字段映射

```yaml
POST /api/v1/dg/ocr/templates/{templateId}/fields

Request Body:
  businessFieldId: string
  fieldPriority: integer
  archiveTypePriority: integer

Response 201:
  data: FieldMapping
```

### 7.3 更新字段映射

```yaml
PUT /api/v1/dg/ocr/templates/{templateId}/fields/{fieldId}

Request Body:
  fieldPriority: integer
  archiveTypePriority: integer

Response 200:
  data: FieldMapping
```

### 7.4 删除字段映射

```yaml
DELETE /api/v1/dg/ocr/templates/{templateId}/fields/{fieldId}

Response 204
```

### 7.5 添加 OCR 返回字段

```yaml
POST /api/v1/dg/ocr/template-fields/{fieldMappingId}/ocr-fields

Request Body:
  label: string           # 字段标签（中文）
  jsonKey: string         # JSON Key
  priority: integer       # 优先级（1最高）

Response 201:
  data: OCRReturnField
```

### 7.6 更新 OCR 返回字段

```yaml
PUT /api/v1/dg/ocr/ocr-fields/{ocrFieldId}

Request Body:
  label: string
  jsonKey: string
  priority: integer

Response 200:
  data: OCRReturnField
```

### 7.7 删除 OCR 返回字段

```yaml
DELETE /api/v1/dg/ocr/ocr-fields/{ocrFieldId}

Response 204
```

### 7.8 调整优先级

```yaml
PUT /api/v1/dg/ocr/ocr-fields/{ocrFieldId}/priority

Request Body:
  priority: integer       # 新优先级

Response 200:
  data: OCRReturnField
```

---

## 8. OCR 任务 API (ocr-api)

### 8.1 创建 OCR 任务

```yaml
POST /api/v1/dg/ocr/tasks

Request Body:
  batchId: string         # 档案批次ID
  templateId: string      # OCR模板ID
  divisionId: string
  taskMode: single|batch  # 任务模式

Response 201:
  data: OCRTask

  OCRTask:
    id: string
    taskNo: string
    status: pending|processing|paused|completed|failed|cancelled
    totalCount: integer
    completedCount: integer
    progress: number       # 0-100
    createdAt: string
```

### 8.2 获取任务列表

```yaml
GET /api/v1/dg/ocr/tasks

Query Parameters:
  divisionId: string
  status: string          # 状态过滤
  page: integer
  pageSize: integer

Response 200:
  data: PaginatedResponse<OCRTask>
```

### 8.3 获取任务详情

```yaml
GET /api/v1/dg/ocr/tasks/{id}

Response 200:
  data: OCRTask
```

### 8.4 获取子任务列表

```yaml
GET /api/v1/dg/ocr/tasks/{id}/subtasks

Response 200:
  data: OCRSubtask[]

  OCRSubtask:
    id: string
    subtaskNo: string
    archiveId: string
    status: pending|processing|completed|failed
    retryCount: integer
    createdAt: string
```

### 8.5 取消任务

```yaml
POST /api/v1/dg/ocr/tasks/{id}/cancel

Response 200:
  data: OCRTask
```

### 8.6 暂停任务

```yaml
POST /api/v1/dg/ocr/tasks/{id}/pause

Response 200:
  data: OCRTask
```

### 8.7 恢复任务

```yaml
POST /api/v1/dg/ocr/tasks/{id}/resume

Response 200:
  data: OCRTask
```

---

## 9. 模板验证 API (ocr-api)

### 9.1 启动模板验证

```yaml
POST /api/v1/dg/ocr/templates/{templateId}/validate

Request Body:
  archiveId: string       # 验证档案ID
  modelId: string         # OCR模型ID
  systemPrompt: string    # 系统提示词
  userPrompt: string      # 用户提示词
  fieldMappings: FieldMapping[]

Response 201:
  data:
    validationId: string
    taskId: string
    status: pending
```

### 9.2 获取验证状态

```yaml
GET /api/v1/dg/ocr/validations/{validationId}

Response 200:
  data:
    id: string
    templateId: string
    archiveId: string
    status: pending|processing|success|failed
    progress: number
    currentStep: string
    estimatedTimeRemaining: integer  # 秒
    ocrResult: OCRResult
```

### 9.3 获取验证结果

```yaml
GET /api/v1/dg/ocr/validations/{validationId}/results

Response 200:
  data:
    fields: OCRFieldResult[]
    rawJson: object

  OCRFieldResult:
    fieldName: string
    fieldValue: string
    confidence: number
    bbox: object            # {x, y, width, height, page}
    sourceOcrField: string
```

### 9.4 提交满意度反馈

```yaml
POST /api/v1/dg/ocr/validations/{validationId}/feedback

Request Body:
  satisfactionRating: satisfied|neutral|unsatisfied
  satisfactionFeedback: string

Response 200:
  data: TemplateValidation
```

---

## 10. 提示词模板 API (main-api)

### 10.1 获取提示词模板列表

```yaml
GET /api/v1/dg/prompt-templates

Query Parameters:
  archiveType: string     # 按档案类型筛选
  templateType: system|user

Response 200:
  data: PromptTemplate[]
```

### 10.2 获取提示词模板详情

```yaml
GET /api/v1/dg/prompt-templates/{id}

Response 200:
  data: PromptTemplate
```

---

## 11. 错误码

| 错误码 | 说明 |
|--------|------|
| 400 | 请求参数错误 |
| 401 | 未授权 |
| 403 | 权限不足 |
| 404 | 资源不存在 |
| 409 | 资源冲突（如名称重复） |
| 422 | 业务校验失败 |
| 429 | 请求过于频繁 |
| 500 | 服务器内部错误 |

---

## 12. 相关文档

| 文档 | 路径 |
|------|------|
| 权限矩阵 | `docs/05-api/permission-matrix.md` |
| OCR 流程设计 | `docs/06-detail-design/ocr-workflow.md` |
| 数据模型 | `docs/04-data-model/entity-analysis.md` |

---

**文档版本**: 1.0
**创建时间**: 2026-03-23
**最后更新**: 2026-03-23
