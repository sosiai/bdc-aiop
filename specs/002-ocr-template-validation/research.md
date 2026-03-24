# Research: OCR模板验证界面

**Feature**: OCR模板验证界面
**Date**: 2026-03-22
**Purpose**: Research technical decisions and best practices for implementation

---

## 1. State Management

### Decision: Zustand

**Rationale**:
- 轻量级，无样板代码
- 原生 TypeScript 支持
- 支持持久化和中间件
- 与 React Context 相比性能更好
- 项目已选择 Zustand 作为状态管理方案

**Alternatives Considered**:
- Redux Toolkit: 过重，需要更多样板代码
- React Context: 性能较差，不适合高频更新场景
- Jotai: 原子化状态管理，学习成本较高

**Implementation Pattern**:
```typescript
// stores/templateStore.ts
interface TemplateState {
  // Archive selection
  selectedArchive: Archive | null;
  archiveList: Archive[];

  // Field configuration
  fieldMappings: FieldMapping[];
  selectedBusinessFields: BusinessField[];

  // Model settings
  selectedModel: string;
  systemPrompt: string;
  userPrompt: string;

  // Results
  recognitionResult: OCRResult | null;
  isProcessing: boolean;

  // Template
  templateName: string;
  templateStatus: 'draft' | 'official';
}
```

---

## 2. PDF Preview

### Decision: react-pdf

**Rationale**:
- 专门的 React PDF 渲染库
- 支持分页、缩放、文本选择
- 活跃的社区维护
- 支持自定义渲染器

**Alternatives Considered**:
- PDF.js 直接集成: 需要更多自定义代码
- iframe embed: 用户体验差，无法自定义样式

**Implementation Notes**:
- 使用 `pdfjs-dist` worker
- 支持多页 PDF 的缩略图导航
- 需要处理跨域问题（档案文件从 MinIO/OSS 加载）

---

## 3. Image Annotation

### Decision: Custom SVG Overlay

**Rationale**:
- 轻量级，无需引入大型库
- 完全可控的渲染逻辑
- 支持点击交互
- 易于与 bbox 坐标系统对接

**Implementation Pattern**:
```typescript
// bbox 坐标系统
interface BBox {
  x: number;      // 左上角 x (0-1 相对坐标)
  y: number;      // 左上角 y (0-1 相对坐标)
  width: number;  // 宽度 (0-1 相对坐标)
  height: number; // 高度 (0-1 相对坐标)
}

// SVG overlay 按图片实际尺寸比例计算
<svg className="absolute inset-0">
  {bboxes.map(bbox => (
    <rect
      x={bbox.x * imageWidth}
      y={bbox.y * imageHeight}
      width={bbox.width * imageWidth}
      height={bbox.height * imageHeight}
      stroke="red"
      fill="transparent"
      onClick={() => highlightField(bbox.fieldId)}
    />
  ))}
</svg>
```

---

## 4. Drag & Drop for Priority

### Decision: @dnd-kit

**Rationale**:
- 现代化的拖拽库
- 支持键盘和屏幕阅读器（无障碍）
- 活跃的维护和文档
- 与 React 完美集成

**Alternatives Considered**:
- react-beautiful-dnd: 进入维护模式
- react-dnd: 配置复杂

**Implementation Pattern**:
- 使用 `useSortable` hook
- 垂直列表排序
- 支持拖拽手柄和视觉反馈

---

## 5. Form Validation

### Decision: React Hook Form + Zod

**Rationale**:
- React Hook Form: 高性能，非受控组件
- Zod: 运行时类型安全，与 TypeScript 完美配合
- Shadcn/UI 表单组件已集成 RHF

**Validation Rules**:
- 模板名称: 必填，2-100字符
- 档案类别: 必填
- 字段映射: 至少配置一个字段
- 提示词: 最大5000字符

---

## 6. Auto-save Strategy

### Decision: Debounce + localStorage Fallback

**Rationale**:
- 防抖避免频繁保存（每30秒）
- localStorage 作为离线备份
- 恢复时提示用户是否继续上次会话

**Implementation Pattern**:
```typescript
// 防抖保存
const debouncedSave = useMemo(
  () => debounce(saveDraft, 30000),
  [saveDraft]
);

// localStorage 备份
useEffect(() => {
  const saved = localStorage.getItem('template_draft');
  if (saved) {
    // 提示用户恢复
  }
}, []);
```

---

## 7. Pinyin Generation for JSON Key

### Decision: pinyin-pro

**Rationale**:
- 纯 JavaScript 实现，无依赖
- 支持多音字处理
- 体积小巧

**Implementation Pattern**:
```typescript
import { pinyin } from 'pinyin-pro';

function generateJSONKey(chineseLabel: string): string {
  return pinyin(chineseLabel, { toneType: 'none', type: 'array' })
    .join('_')
    .toLowerCase()
    .replace(/\s+/g, '_');
}

// "登记时间" -> "deng_ji_shi_jian"
```

---

## 8. Prompt Auto-generation

### Decision: Template-based Generation

**Rationale**:
- 基于字段配置动态生成
- 可自定义前缀和后缀
- 支持字段描述和类型信息

**Template Pattern**:
```typescript
function generatePrompt(fields: FieldMapping[]): string {
  const fieldDescriptions = fields.map(f => {
    const ocrFields = f.ocrFields.map(o => `"${o.label}"`).join(' 或 ');
    return `- ${f.businessField.name}: 从 ${ocrFields} 中提取`;
  }).join('\n');

  return `请从以下档案中提取指定字段信息：
${fieldDescriptions}

请以 JSON 格式返回提取结果。`;
}
```

---

## 9. API Polling Strategy

### Decision: TanStack Query with Polling

**Rationale**:
- TanStack Query 是项目标准
- 内置轮询和缓存机制
- 自动重试和错误处理

**Implementation Pattern**:
```typescript
const { data: result } = useQuery({
  queryKey: ['ocr-result', taskId],
  queryFn: () => fetchOCRResult(taskId),
  enabled: !!taskId && isProcessing,
  refetchInterval: (data) =>
    data?.status === 'completed' ? false : 2000,
});
```

---

## 10. Component Splitting Strategy

### Decision: Feature-based Co-location

**Rationale**:
- 相关组件放在一起
- 易于维护和测试
- 清晰的边界

**Structure**:
```
systems/data_governance/template_validation/
├── components/          # UI 组件
├── hooks/              # 业务逻辑 hooks
├── stores/             # 状态管理
├── types/              # TypeScript 类型
├── utils/              # 工具函数
└── index.tsx           # 主入口
```

---

## Summary

| Decision | Choice | Status |
|----------|--------|--------|
| State Management | Zustand | ✅ Confirmed |
| PDF Preview | react-pdf | ✅ Confirmed |
| Image Annotation | Custom SVG | ✅ Confirmed |
| Drag & Drop | @dnd-kit | ✅ Confirmed |
| Form Validation | RHF + Zod | ✅ Confirmed |
| Auto-save | Debounce + localStorage | ✅ Confirmed |
| Pinyin | pinyin-pro | ✅ Confirmed |
| Prompt Generation | Template-based | ✅ Confirmed |
| API Polling | TanStack Query | ✅ Confirmed |
| Component Structure | Feature-based | ✅ Confirmed |

All key technical decisions have been made. Ready to proceed to Phase 1 design.
