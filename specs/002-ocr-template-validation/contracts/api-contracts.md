# API Contracts: OCR模板验证界面

**Feature**: OCR模板验证界面
**Base URL**: `/api/v1/dg`
**Date**: 2026-03-22

---

## 1. Archive APIs

### 1.1 Search Archives

```http
GET /archives
```

**Query Parameters**:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| batchId | string | No | 档案批次ID |
| archiveTypeId | string | No | 档案类别ID |
| businessId | string | No | 业务号（模糊搜索） |
| page | number | No | 页码，默认1 |
| pageSize | number | No | 每页数量，默认20 |

**Response** (200 OK):

```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "uuid",
        "businessId": "202503220001",
        "archiveTypeId": "uuid",
        "archiveTypeName": "买卖合同",
        "batchId": "uuid",
        "batchName": "海淀2025Q1批次",
        "pageCount": 5,
        "fileUrl": "https://minio.example.com/archives/uuid.pdf",
        "fileType": "pdf",
        "status": "completed",
        "createdAt": "2026-03-22T10:30:00Z"
      }
    ],
    "total": 100,
    "page": 1,
    "pageSize": 20
  },
  "message": "Success",
  "code": 200
}
```

---

### 1.2 Upload Archive

```http
POST /archives/upload
```

**Request Body** (multipart/form-data):

| Name | Type | Required | Description |
|------|------|----------|-------------|
| file | File | Yes | 档案文件（jpg/png/pdf，最大20MB） |
| archiveTypeId | string | Yes | 档案类别ID |

**Response** (201 Created):

```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "businessId": null,
    "archiveTypeId": "uuid",
    "archiveTypeName": "买卖合同",
    "pageCount": 1,
    "fileUrl": "https://minio.example.com/archives/uuid.jpg",
    "fileType": "jpg",
    "status": "completed",
    "createdAt": "2026-03-22T10:30:00Z"
  },
  "message": "Upload successful",
  "code": 201
}
```

**Error Responses**:
- 400: Invalid file type or size exceeds limit
- 413: File too large

---

## 2. Business Field APIs

### 2.1 List Business Fields

```http
GET /business-fields
```

**Query Parameters**:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| keyword | string | No | 搜索关键字 |
| type | string | No | 字段类型过滤 |

**Response** (200 OK):

```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "uuid",
        "code": "registration_time",
        "name": "登记时间",
        "type": "date",
        "description": "不动产登记时间",
        "enumValues": null,
        "isPublic": true
      },
      {
        "id": "uuid",
        "code": "transaction_price",
        "name": "交易价格",
        "type": "number",
        "description": "房屋交易价格（万元）",
        "isPublic": true
      }
    ]
  },
  "message": "Success",
  "code": 200
}
```

---

## 3. OCR Recognition APIs

### 3.1 Trigger Recognition

```http
POST /ocr/recognize
```

**Request Body**:

```json
{
  "archiveId": "uuid",
  "templateConfig": {
    "fieldMappings": [
      {
        "businessFieldId": "uuid",
        "ocrFields": [
          {
            "label": "申请日期",
            "jsonKey": "shenqing_riqi",
            "priority": 1
          },
          {
            "label": "受理时间",
            "jsonKey": "shouli_shijian",
            "priority": 2
          }
        ]
      }
    ],
    "modelId": "uuid",
    "systemPrompt": "你是一个专业的OCR识别助手...",
    "userPrompt": "请从档案中提取以下字段..."
  }
}
```

**Response** (202 Accepted):

```json
{
  "success": true,
  "data": {
    "taskId": "uuid",
    "status": "pending",
    "message": "Recognition task created"
  },
  "message": "Task created",
  "code": 202
}
```

---

### 3.2 Get Recognition Result

```http
GET /ocr/result/{taskId}
```

**Path Parameters**:

| Name | Type | Description |
|------|------|-------------|
| taskId | string | 任务ID |

**Response** (200 OK) - Processing:

```json
{
  "success": true,
  "data": {
    "taskId": "uuid",
    "status": "processing",
    "progress": 45,
    "currentStep": "正在识别字段...",
    "estimatedTimeRemaining": 15
  },
  "message": "Processing",
  "code": 200
}
```

**Response** (200 OK) - Completed:

```json
{
  "success": true,
  "data": {
    "taskId": "uuid",
    "status": "completed",
    "progress": 100,
    "fields": [
      {
        "fieldMappingId": "uuid",
        "businessFieldName": "登记时间",
        "value": "2025-03-15",
        "confidence": 0.95,
        "sourceOcrField": "申请日期",
        "bbox": {
          "x": 0.15,
          "y": 0.25,
          "width": 0.2,
          "height": 0.03,
          "page": 1
        },
        "status": "success"
      }
    ],
    "rawJson": {
      "申请日期": "2025-03-15",
      "受理时间": null
    },
    "completedAt": "2026-03-22T10:35:00Z"
  },
  "message": "Success",
  "code": 200
}
```

---

## 4. Template APIs

### 4.1 Create Template

```http
POST /templates
```

**Request Body**:

```json
{
  "name": "买卖合同模板-海淀区",
  "archiveTypeId": "uuid",
  "status": "draft",
  "description": "初始版本",
  "fieldMappings": [
    {
      "businessFieldId": "uuid",
      "ocrFields": [
        {
          "label": "申请日期",
          "jsonKey": "shenqing_riqi",
          "priority": 1,
          "description": "登记申请日期"
        }
      ],
      "validation": {
        "required": true,
        "pattern": "^\\d{4}-\\d{2}-\\d{2}$"
      }
    }
  ],
  "modelId": "uuid",
  "systemPrompt": "你是一个专业的OCR识别助手...",
  "userPrompt": "请从档案中提取以下字段..."
}
```

**Response** (201 Created):

```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "name": "买卖合同模板-海淀区",
    "status": "draft",
    "createdAt": "2026-03-22T10:30:00Z",
    "summary": {
      "fieldCount": 5,
      "archiveTypeName": "买卖合同"
    }
  },
  "message": "Template created",
  "code": 201
}
```

---

### 4.2 Update Template

```http
PUT /templates/{templateId}
```

**Path Parameters**:

| Name | Type | Description |
|------|------|-------------|
| templateId | string | 模板ID |

**Request Body**: Same as Create (partial update supported)

**Response** (200 OK): Same as Create

---

### 4.3 Get Template

```http
GET /templates/{templateId}
```

**Response** (200 OK):

```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "name": "买卖合同模板-海淀区",
    "archiveTypeId": "uuid",
    "archiveTypeName": "买卖合同",
    "status": "draft",
    "description": "初始版本",
    "fieldMappings": [...],
    "modelId": "uuid",
    "systemPrompt": "...",
    "userPrompt": "...",
    "createdAt": "2026-03-22T10:30:00Z",
    "updatedAt": "2026-03-22T10:30:00Z",
    "createdBy": "uuid",
    "divisionId": "uuid"
  },
  "message": "Success",
  "code": 200
}
```

---

### 4.4 Save Template Draft

```http
POST /templates/draft
```

**Request Body**: Same as Create (but auto-saves as draft)

**Response** (200 OK):

```json
{
  "success": true,
  "data": {
    "draftId": "uuid",
    "savedAt": "2026-03-22T10:30:00Z"
  },
  "message": "Draft saved",
  "code": 200
}
```

---

## 5. Prompt Template APIs

### 5.1 List Prompt Templates

```http
GET /prompt-templates
```

**Query Parameters**:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| archiveTypeId | string | No | 按档案类别筛选 |

**Response** (200 OK):

```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "uuid",
        "name": "买卖合同标准模板",
        "archiveTypeId": "uuid",
        "archiveTypeName": "买卖合同",
        "content": "请从档案中提取以下字段：\n1. 登记时间...",
        "isPublic": true
      }
    ]
  },
  "message": "Success",
  "code": 200
}
```

---

## 6. Archive Type APIs

### 6.1 List Archive Types

```http
GET /archive-types
```

**Response** (200 OK):

```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "uuid",
        "code": "MAINTENANCE_CONTRACT",
        "name": "买卖合同",
        "matchKeywords": ["合同", "契约", "补充协议"],
        "matchLogic": "any"
      }
    ]
  },
  "message": "Success",
  "code": 200
}
```

---

## 7. OCR Model APIs

### 7.1 List OCR Models

```http
GET /ocr/models
```

**Response** (200 OK):

```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "uuid",
        "name": "Qwen2-VL",
        "description": "本地多模态大模型",
        "provider": "ollama",
        "isActive": true
      },
      {
        "id": "uuid",
        "name": "内部OCR服务",
        "description": "内部训练模型",
        "provider": "internal",
        "isActive": true
      }
    ]
  },
  "message": "Success",
  "code": 200
}
```

---

## Error Response Format

All errors follow this format:

```json
{
  "success": false,
  "data": null,
  "message": "Error description",
  "code": 400
}
```

**Common Error Codes**:

| Code | Meaning |
|------|---------|
| 400 | Bad Request - Invalid parameters |
| 401 | Unauthorized - Authentication required |
| 403 | Forbidden - Permission denied |
| 404 | Not Found - Resource doesn't exist |
| 413 | Payload Too Large - File too big |
| 422 | Validation Error - Business rule violation |
| 500 | Internal Server Error |
