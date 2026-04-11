# Component Contracts: OCR模板验证界面

**Feature**: OCR模板验证界面
**Date**: 2026-03-22

---

## 1. Layout Structure

```
TemplateValidationPage
├── Header (标题栏)
│   └── "模板验证" 标题
│
├── MainLayout (50%/50% 分屏)
│   ├── LeftPanel (50% 宽度，可滚动)
│   │   ├── Module 1: ArchiveSelector
│   │   ├── Module 2: FieldConfigurator
│   │   ├── Module 3: ModelSettings
│   │   ├── Module 4: ResultPlaceholder (结果占位)
│   │   └── Module 5: TemplateSaver
│   │
│   └── RightPanel (50% 宽度，固定)
│       ├── TopHalf: ImagePreview (原图预览)
│       └── BottomHalf: ResultViewer (结果展示)
│
└── ActionBar (底部操作栏)
    ├── 执行提取按钮
    └── 保存模板按钮
```

---

## 2. Component Interfaces

### ArchiveSelector

**Props**:

```typescript
interface ArchiveSelectorProps {
  // 输入
  mode: 'existing' | 'upload';
  selectedArchive: Archive | null;

  // 搜索
  searchParams: ArchiveSearchParams;
  searchResults: Archive[];
  isLoading: boolean;

  // 上传
  uploadProgress?: number;
  isUploading: boolean;

  // 回调
  onModeChange: (mode: 'existing' | 'upload') => void;
  onSearch: (params: ArchiveSearchParams) => void;
  onSelect: (archive: Archive) => void;
  onUpload: (file: File, archiveTypeId: string) => void;
}
```

**Events**:
- `onModeChange`: 切换选择模式
- `onSearch`: 触发档案搜索
- `onSelect`: 选择档案
- `onUpload`: 上传新档案

---

### FieldConfigurator

**Props**:

```typescript
interface FieldConfiguratorProps {
  // 业务字段列表（从API加载）
  availableFields: BusinessField[];
  isLoadingFields: boolean;

  // 当前配置
  fieldMappings: FieldMapping[];

  // 回调
  onAddField: (businessFieldId: string) => void;
  onRemoveField: (fieldMappingId: string) => void;
  onUpdateOCRFields: (fieldMappingId: string, ocrFields: OCRFieldConfig[]) => void;
  onReorderOCRFields: (fieldMappingId: string, newOrder: OCRFieldConfig[]) => void;
}
```

**Features**:
- 业务字段搜索和多选
- 每个字段可配置多个OCR返回字段
- 拖拽排序调整优先级
- 自动生成JSON Key（拼音）
- 显示赋值逻辑说明

---

### ModelSettings

**Props**:

```typescript
interface ModelSettingsProps {
  // 模型列表
  models: OCRModel[];
  selectedModelId: string;

  // 提示词
  systemPrompt: string;
  userPrompt: string;
  charCount: number;
  maxChars: number;

  // 模板库
  promptTemplates: PromptTemplate[];
  isLoadingTemplates: boolean;

  // 回调
  onModelChange: (modelId: string) => void;
  onSystemPromptChange: (prompt: string) => void;
  onUserPromptChange: (prompt: string) => void;
  onApplyTemplate: (template: PromptTemplate) => void;
}
```

**Features**:
- 模型下拉选择
- 用户提示词自动生成
- 字数统计显示
- 模板库弹窗
- 历史记录（可选）

---

### ImagePreview

**Props**:

```typescript
interface ImagePreviewProps {
  // 档案信息
  archive: Archive | null;
  currentPage: number;

  // 图片操作
  zoom: number;           // 0.25 - 2.0
  rotation: number;       // 0, 90, 180, 270

  // 标注
  annotations: Annotation[];
  selectedAnnotationId?: string;

  // 回调
  onZoomChange: (zoom: number) => void;
  onRotationChange: (rotation: number) => void;
  onPageChange: (page: number) => void;
  onAnnotationClick: (annotationId: string) => void;
  onToggleAnnotations: (show: boolean) => void;
}

interface Annotation {
  id: string;
  fieldId: string;
  fieldName: string;
  bbox: BBox;
  confidence?: number;
}
```

**Features**:
- 图片/PDF 预览
- 缩放（25%-200%）
- 旋转（90度递增）
- PDF 分页
- bbox 标注叠加
- 标注点击交互

---

### ResultViewer

**Props**:

```typescript
interface ResultViewerProps {
  // 状态
  status: 'idle' | 'running' | 'completed' | 'failed';
  progress?: number;
  currentStep?: string;
  estimatedTimeRemaining?: number;
  error?: string;

  // 结果
  result?: OCRResult;

  // 视图
  viewMode: 'form' | 'json';

  // 回调
  onViewModeChange: (mode: 'form' | 'json') => void;
  onRetry: () => void;
  onFieldClick: (fieldId: string) => void;  // 高亮对应标注
}
```

**States**:
- `idle`: 显示提示信息"点击执行提取开始识别"
- `running`: 显示进度条、步骤、预计时间
- `completed`: 显示结果表格或JSON
- `failed`: 显示错误信息和重试按钮

---

### TemplateSaver

**Props**:

```typescript
interface TemplateSaverProps {
  // 模板信息
  name: string;
  status: 'draft' | 'official';
  description: string;

  // 摘要
  summary: {
    fieldCount: number;
    archiveTypeName: string;
  };

  // 满意度
  showSatisfaction: boolean;
  satisfaction?: {
    rating: 'satisfied' | 'neutral' | 'unsatisfied';
    feedback?: string;
  };

  // 回调
  onNameChange: (name: string) => void;
  onStatusChange: (status: 'draft' | 'official') => void;
  onDescriptionChange: (desc: string) => void;
  onSatisfactionChange: (rating: 'satisfied' | 'neutral' | 'unsatisfied', feedback?: string) => void;
}
```

**Features**:
- 模板名称输入
- 状态单选（草稿/正式）
- 变更说明文本域
- 配置摘要显示
- 满意度反馈（识别完成后）

---

## 3. Shared Hooks

### useTemplateValidation

```typescript
function useTemplateValidation(): {
  // 状态
  state: TemplateValidationState;
  isDirty: boolean;
  canExecute: boolean;
  canSave: boolean;

  // Actions
  actions: {
    // Archive
    searchArchives: (params: ArchiveSearchParams) => Promise<void>;
    selectArchive: (archive: Archive) => void;
    uploadArchive: (file: File, archiveTypeId: string) => Promise<void>;

    // Fields
    addFieldMapping: (businessFieldId: string) => void;
    removeFieldMapping: (fieldMappingId: string) => void;
    updateOCRFields: (fieldMappingId: string, ocrFields: OCRFieldConfig[]) => void;
    reorderOCRFields: (fieldMappingId: string, newOrder: OCRFieldConfig[]) => void;

    // Model
    selectModel: (modelId: string) => void;
    updateSystemPrompt: (prompt: string) => void;
    updateUserPrompt: (prompt: string) => void;
    regeneratePrompt: () => void;

    // Recognition
    executeRecognition: () => Promise<void>;
    retryRecognition: () => Promise<void>;

    // Template
    updateTemplateInfo: (info: Partial<TemplateInfo>) => void;
    saveTemplate: (andTest?: boolean) => Promise<void>;
    submitSatisfaction: (rating: string, feedback?: string) => Promise<void>;
  };
}
```

---

### useArchiveSearch

```typescript
function useArchiveSearch(): {
  params: ArchiveSearchParams;
  results: Archive[];
  isLoading: boolean;
  hasMore: boolean;

  setBatchId: (id: string) => void;
  setArchiveTypeId: (id: string) => void;
  setBusinessId: (id: string) => void;
  loadMore: () => void;
  reset: () => void;
}
```

---

### useFieldMapping

```typescript
function useFieldMapping(fieldMappingId: string): {
  mapping: FieldMapping | undefined;
  availableFields: BusinessField[];

  addOCRField: (label: string) => void;
  updateOCRField: (ocrFieldId: string, updates: Partial<OCRFieldConfig>) => void;
  removeOCRField: (ocrFieldId: string) => void;
  reorderOCRFields: (newOrder: string[]) => void;
}
```

---

### useOCRRecognition

```typescript
function useOCRRecognition(): {
  status: RecognitionStatus;
  result?: OCRResult;
  error?: string;

  execute: (config: RecognitionConfig) => Promise<void>;
  retry: () => Promise<void>;
  poll: () => Promise<void>;
}
```

---

## 4. Store Interface

```typescript
interface TemplateStore {
  // State
  archive: ArchiveSlice;
  fields: FieldsSlice;
  model: ModelSlice;
  recognition: RecognitionSlice;
  template: TemplateSlice;

  // Actions
  reset: () => void;
  loadDraft: (draftId: string) => Promise<void>;
  saveDraft: () => Promise<void>;
}

// Usage
const useTemplateStore = create<TemplateStore>((set, get) => ({
  // ... implementation
}));
```

---

## 5. Event Flow

### 档案选择流程

```
User clicks "选择档案"
  → ArchiveSelector opens
  → User searches/filters
  → API: GET /archives
  → User selects archive
  → onSelect callback
  → Store updates selectedArchive
  → ImagePreview loads fileUrl
  → Archive type determined
```

### 字段配置流程

```
User clicks "添加字段"
  → Field selector modal opens
  → User searches business fields
  → API: GET /business-fields
  → User selects field
  → addFieldMapping action
  → Store adds new FieldMapping
  → FieldConfigurator re-renders
  → User configures OCR fields
  → updateOCRFields action
  → Auto-generate JSON keys
```

### 执行识别流程

```
User clicks "执行提取"
  → validate configuration
  → API: POST /ocr/recognize
  → Store updates status to 'running'
  → ResultViewer shows progress
  → Poll API: GET /ocr/result/{taskId}
  → On complete: Store updates result
  → ImagePreview shows annotations
  → ResultViewer shows results
```

### 保存模板流程

```
User clicks "保存模板"
  → validate template info
  → API: POST /templates
  → Store updates isDirty to false
  → Show success message
  → If "保存并测试": trigger batch test
```

---

## 6. Accessibility Requirements

- All interactive elements must be keyboard accessible
- Color contrast ratio minimum 4.5:1
- Form fields must have associated labels
- Loading states must be announced to screen readers
- Error messages must be clearly associated with inputs
- Drag and drop must have keyboard alternatives
