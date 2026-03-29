# Data Model: OCR模板验证界面

**Feature**: OCR模板验证界面
**Date**: 2026-03-22

---

## 1. Frontend Types

### OCRTemplate (OCR模板)

```typescript
interface OCRTemplate {
  id: string;                    // UUID
  name: string;                  // 模板名称
  archiveTypeId: string;         // 档案类别ID
  archiveTypeName: string;       // 档案类别名称（冗余，用于显示）
  status: 'draft' | 'official';  // 模板状态
  description?: string;          // 变更说明

  // 字段映射配置
  fieldMappings: FieldMapping[];

  // 模型配置
  modelId: string;               // OCR模型ID
  systemPrompt: string;          // 系统提示词
  userPrompt: string;            // 用户提示词

  // 元数据
  createdAt: string;             // ISO 8601
  updatedAt: string;             // ISO 8601
  createdBy: string;             // 创建人ID
  divisionId: string;            // 区县ID（数据隔离）
}
```

### FieldMapping (字段映射)

```typescript
interface FieldMapping {
  id: string;                    // UUID
  businessFieldId: string;       // 业务字段ID
  businessFieldName: string;     // 业务字段名称
  businessFieldType: FieldType;  // 字段类型

  // OCR返回字段配置（按优先级排序）
  ocrFields: OCRFieldConfig[];

  // 验证规则
  validation?: ValidationRule;
}

type FieldType = 'text' | 'number' | 'date' | 'enum' | 'boolean';

interface OCRFieldConfig {
  id: string;                    // UUID
  label: string;                 // 字段标签（中文）
  jsonKey: string;               // JSON Key（拼音/英文）
  priority: number;              // 优先级（1最高）
  description?: string;          // 字段描述
}

interface ValidationRule {
  required?: boolean;
  pattern?: string;              // 正则表达式
  min?: number;
  max?: number;
  enum?: string[];               // 枚举值
}
```

### Archive (档案文件)

```typescript
interface Archive {
  id: string;                    // UUID
  businessId: string;            // 业务号
  archiveTypeId: string;         // 档案类别ID
  archiveTypeName: string;       // 档案类别名称
  batchId: string;               // 批次ID
  pageCount: number;             // 页数
  fileUrl: string;               // 文件URL
  fileType: 'pdf' | 'jpg' | 'png';
  status: 'pending' | 'preprocessing' | 'completed' | 'failed';
  divisionId: string;            // 区县ID
}

interface ArchiveSearchParams {
  batchId?: string;
  archiveTypeId?: string;
  businessId?: string;           // 模糊搜索
  page?: number;
  pageSize?: number;
}
```

### OCRResult (识别结果)

```typescript
interface OCRResult {
  taskId: string;                // 任务ID
  status: 'pending' | 'processing' | 'completed' | 'failed';
  progress?: number;             // 进度 0-100
  currentStep?: string;          // 当前步骤描述
  estimatedTimeRemaining?: number; // 预计剩余时间（秒）

  // 识别结果
  fields: OCRFieldResult[];
  rawJson?: Record<string, any>; // 原始JSON

  // 元数据
  completedAt?: string;
  errorMessage?: string;
}

interface OCRFieldResult {
  fieldMappingId: string;        // 字段映射ID
  businessFieldName: string;     // 业务字段名
  value: string;                 // 识别值
  confidence: number;            // 置信度 0-1
  sourceOcrField?: string;       // 来源OCR字段
  bbox?: BBox;                   // 位置坐标
  status: 'success' | 'empty' | 'low_confidence';
}

interface BBox {
  x: number;                     // 左上角x（相对坐标0-1）
  y: number;                     // 左上角y（相对坐标0-1）
  width: number;                 // 宽度（相对坐标0-1）
  height: number;                // 高度（相对坐标0-1）
  page?: number;                 // PDF页码
}
```

### BusinessField (业务字段)

```typescript
interface BusinessField {
  id: string;                    // UUID
  code: string;                  // 字段编码（唯一）
  name: string;                  // 字段名称
  type: FieldType;               // 字段类型
  description?: string;          // 描述
  enumValues?: EnumValue[];      // 枚举值（type=enum时）
  isPublic: boolean;             // 是否公共字段
  divisionId?: string;           // 区县ID（私有字段时）
}

interface EnumValue {
  value: string;
  label: string;
}
```

### PromptTemplate (提示词模板)

```typescript
interface PromptTemplate {
  id: string;                    // UUID
  name: string;                  // 模板名称
  archiveTypeId?: string;        // 适用档案类别（可选）
  content: string;               // 模板内容
  isPublic: boolean;             // 是否公共模板
  divisionId?: string;           // 区县ID
}
```

### OCRModel (OCR模型)

```typescript
interface OCRModel {
  id: string;                    // UUID
  name: string;                  // 模型名称
  description?: string;          // 描述
  provider: 'internal' | 'ollama' | 'custom';
  config?: Record<string, any>;  // 额外配置
  isActive: boolean;
}
```

---

## 2. Store State Shape

```typescript
interface TemplateValidationState {
  // UI状态
  activeModule: 'archive' | 'field' | 'model' | 'result' | 'save';
  isDirty: boolean;              // 是否有未保存更改
  lastSavedAt?: string;

  // 档案选择
  archiveSelection: {
    mode: 'existing' | 'upload';
    selectedArchive: Archive | null;
    searchParams: ArchiveSearchParams;
    searchResults: Archive[];
    isLoading: boolean;
    uploadProgress?: number;
  };

  // 字段配置
  fieldConfiguration: {
    businessFields: BusinessField[];      // 可选的业务字段列表
    selectedFields: FieldMapping[];       // 已配置的字段映射
    isConfiguring: boolean;
  };

  // 模型设置
  modelSettings: {
    models: OCRModel[];                   // 可用模型列表
    selectedModelId: string;
    systemPrompt: string;
    userPrompt: string;
    promptTemplates: PromptTemplate[];
    charCount: number;
  };

  // 识别执行
  recognition: {
    taskId?: string;
    status: 'idle' | 'running' | 'completed' | 'failed';
    result?: OCRResult;
    error?: string;
  };

  // 模板保存
  templateSave: {
    name: string;
    status: 'draft' | 'official';
    description: string;
    summary: {
      fieldCount: number;
      archiveTypeName: string;
    };
    satisfaction?: {
      rating: 'satisfied' | 'neutral' | 'unsatisfied';
      feedback?: string;
    };
  };
}
```

---

## 3. Validation Rules

### FieldMapping Validation

- `businessFieldId`: 必填
- `ocrFields`: 至少一个，每个需要 `label` 和 `jsonKey`
- `ocrFields` 优先级: 1-n，数字越小优先级越高

### OCRTemplate Validation

- `name`: 必填，2-100字符
- `archiveTypeId`: 必填
- `fieldMappings`: 至少一个
- `modelId`: 必填
- `userPrompt`: 最大5000字符

### Archive Upload Validation

- 文件类型: jpg, png, pdf
- 文件大小: 最大20MB
- `archiveTypeId`: 上传时必填

---

## 4. Relationships

```
OCRTemplate
├── belongs to: ArchiveType (archiveTypeId)
├── has many: FieldMapping
│   ├── belongs to: BusinessField (businessFieldId)
│   └── has many: OCRFieldConfig
├── belongs to: OCRModel (modelId)
└── belongs to: Division (divisionId)

Archive
├── belongs to: ArchiveType (archiveTypeId)
├── belongs to: ArchiveBatch (batchId)
└── belongs to: Division (divisionId)

OCRResult
├── belongs to: OCRTask (taskId)
└── has many: OCRFieldResult
    └── references: FieldMapping (fieldMappingId)

PromptTemplate
├── belongs to: ArchiveType (archiveTypeId, optional)
└── belongs to: Division (divisionId, for private templates)
```

---

## 5. State Transitions

### Template Status

```
draft --> official (用户手动发布)
draft --> deleted (用户删除)
official --> draft (用户撤回，需确认)
```

### Recognition Task Status

```
idle --> running (用户点击"执行提取")
running --> completed (识别成功)
running --> failed (识别失败)
completed/failed --> running (用户重新执行)
```

### Archive Upload Status

```
selected --> uploading (开始上传)
uploading --> completed (上传成功)
uploading --> failed (上传失败)
failed --> uploading (重试)
```
