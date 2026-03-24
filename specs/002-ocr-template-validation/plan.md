# Implementation Plan: OCR模板验证界面

**Branch**: `002-ocr-template-validation` | **Date**: 2026-03-24 | **Spec**: [spec.md](./spec.md)

## Summary

完整的模板验证界面 - 左侧配置面板(50%) + 右侧预览区域(50%)的单页面一体化界面，支持档案选择、字段设置、模型设置、处理结果展示和保存模板功能。

**技术方案**: 基于现有 `frontend/src/systems/data_governance/template/` 模块扩展，后端复用现有 OCR-API (`/dg/ocr/templates`, `/dg/ocr/validations`, `/dg/ocr/tasks`) 模板验证相关接口。

## Technical Context

**Language/Version**: Python 3.12+ (后端), TypeScript 5.x (前端)
**Primary Dependencies**: FastAPI, SQLModel, aio-pika, uv (后端) | React 18, Vite, TanStack Router/Query/Table, Shadcn/UI, Tailwind, Zustand, @dnd-kit, react-pdf (前端)
**Storage**: PostgreSQL 16+ (pg_vector), Redis 7, MinIO/OSS
**Testing**: pytest (后端), Playwright (前端)
**Target Platform**: Linux server (政务云 main-api + ocr-api), 院内服务器 (ocr-worker)
**Project Type**: Web application (前后端分离)
**Performance Goals**: 识别响应 ≤30秒, 页面切换 ≤1秒, 自动保存 100%, 标注框位置准确率 ≥95%
**Constraints**: <200ms p95 for API响应, OCR任务超时60秒+3次重试
**Scale/Scope**: 5+ 区县, 每日 >1000 验证任务, >50 同时在线用户

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Rule | Status | Evidence |
|------|--------|----------|
| 完全通信隔离 (API/MQ only) | ✅ PASS | 使用 `/dg/ocr/validations` REST API，无跨服务 import |
| 多租户隔离 (division_id) | ✅ PASS | 所有模板/验证模型包含 division_id |
| UUID 主键 | ✅ PASS | OCR models 使用 UUID |
| 软删除 (is_deleted + deleted_at) | ✅ PASS | OCR models 包含 SoftDeleteMixin |
| UTC 时间 | ✅ PASS | TimestampMixin |
| API 响应格式 | ✅ PASS | `{ success, data, message, code }` |
| 禁止引入新依赖 | ✅ PASS | 仅使用白名单内技术栈（Zustand, @dnd-kit, react-pdf, pinyin-pro, RHF+Zod） |

## Project Structure

### Documentation (this feature)

```text
specs/002-ocr-template-validation/
├── plan.md              # This file
├── research.md          # Phase 0 output (10 research items)
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output (API contracts + component contracts)
└── tasks.md             # Phase 2 output
```

### Source Code (repository root)

```text
frontend/
├── src/
│   ├── routes/_layout/data-governance/
│   │   └── template-validation.tsx   # Route file
│   └── systems/data_governance/template/
│       ├── api/
│       │   ├── ocr-client.ts         # OCR API client (扩展)
│       │   └── ocr-types.ts         # OCR types (扩展)
│       ├── components/
│       │   ├── ArchiveSelector.tsx    # 档案选择
│       │   ├── FieldConfiguration.tsx # 字段配置
│       │   ├── ImagePreview.tsx       # 图片预览+标注
│       │   ├── ModelSettings.tsx      # 模型设置
│       │   ├── ResultViewer.tsx       # 结果查看
│       │   └── TemplateSaver.tsx      # 模板保存
│       ├── pages/
│       │   └── TemplateValidationPage.tsx # 主页面
│       ├── hooks/
│       │   ├── useArchiveSearch.ts
│       │   ├── useFieldMapping.ts
│       │   ├── useModelConfig.ts
│       │   └── useOCRRecognition.ts
│       ├── stores/
│       │   └── templateStore.ts       # Zustand store
│       ├── types/
│       │   └── index.ts
│       └── utils/
│           ├── bbox.ts                # 边界框计算
│           ├── pinyin.ts             # 中文转拼音
│           └── promptGenerator.ts     # 提示词生成
└── tests/

services/ocr-api/
├── app/
│   ├── models.py           # 已有模板/验证模型
│   ├── schemas.py         # 已有 schemas (扩展)
│   ├── crud.py            # 已有 CRUD (扩展)
│   └── api/routes/
│       ├── templates.py    # 已有模板接口 (扩展)
│       ├── validations.py  # 已有验证接口 (扩展)
│       └── tasks.py        # 已有任务接口 (扩展)
└── tests/

services/ocr-worker/
├── worker/
│   ├── consumer/           # RabbitMQ consumers
│   ├── ollama/             # Ollama client
│   └── processor/          # OCR processor
└── tests/
```

**Structure Decision**: 复用现有 `frontend/src/systems/data_governance/template/` 模块结构，后端扩展现有 OCR-API 接口。

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| 无 | - | - |

## Phase 0: Research

### Research Summary (已完成的10个技术决策)

| Decision | Choice | Status |
|----------|--------|--------|
| State Management | Zustand | ✅ Confirmed |
| PDF Preview | react-pdf | ✅ Confirmed |
| Image Annotation | Custom SVG Overlay | ✅ Confirmed |
| Drag & Drop | @dnd-kit | ✅ Confirmed |
| Form Validation | React Hook Form + Zod | ✅ Confirmed |
| Auto-save | Debounce + localStorage | ✅ Confirmed |
| Pinyin | pinyin-pro | ✅ Confirmed |
| Prompt Generation | Template-based | ✅ Confirmed |
| API Polling | TanStack Query | ✅ Confirmed |
| Component Structure | Feature-based Co-location | ✅ Confirmed |

## Phase 1: Design

### Data Model Extensions

**前端 Types** (扩展 `ocr-types.ts`):
```typescript
interface FieldMapping {
  businessFieldId: string
  businessFieldName: string
  ocrReturnFields: OcrReturnField[]  // 按优先级排序
}

interface TemplateConfig {
  templateId?: string
  archiveType: string
  modelName: string
  systemPrompt: string
  userPrompt: string
  fieldMappings: FieldMapping[]
}

interface ValidationState {
  archiveId?: string
  uploadedFile?: File
  config: TemplateConfig
  processState: ProcessState
  ocrResult?: OcrResult
  satisfaction?: SatisfactionRating
}
```

**后端 Models** (已有，无需新增):
- `OcrTemplate` - 模板定义
- `TemplateVersion` - 模板版本
- `TemplateField` - 业务字段映射
- `OcrReturnField` - OCR 返回字段
- `TemplateValidation` - 验证记录
- `OcrResult` - 识别结果

### API Contracts

**核心接口** (已有，验证路径):
| Method | Path | Purpose |
|--------|------|---------|
| POST | `/dg/ocr/validations` | 创建验证任务 |
| GET | `/dg/ocr/validations/{id}` | 获取验证结果 |
| POST | `/dg/ocr/validations/{id}/feedback` | 提交满意度 |
| GET | `/dg/ocr/templates` | 列表模板(包含提示词模板) |
| POST | `/dg/ocr/templates` | 创建模板 |
| PUT | `/dg/ocr/templates/{id}` | 更新模板 |

### Key Implementation Details

1. **分屏布局**: CSS Grid `grid-template-columns: 50% 50%`
2. **图片标注**: SVG overlay + red rect (bbox 坐标来自 OCR 结果)
3. **自动保存**: `useEffect` + `setInterval` 30秒触发，保存到 `localStorage`
4. **提示词生成**: 根据 `fieldMappings` 拼接字段列表到 prompt 模板
5. **进度显示**: TanStack Query 轮询 `/dg/ocr/validations/{id}` 获取 progress

## Constitution Check (Post-Design)

*GATE: Must pass after Phase 1 design.*

| Rule | Status | Evidence |
|------|--------|----------|
| 完全通信隔离 (API/MQ only) | ✅ PASS | 仅使用 REST API |
| 多租户隔离 (division_id) | ✅ PASS | 前端请求携带 division_id，后端强制注入 |
| UUID 主键 | ✅ PASS | 无新主键 |
| 软删除 | ✅ PASS | 无物理删除 |
| API 响应格式 | ✅ PASS | 复用现有响应包装 |
| 禁止引入新依赖 | ✅ PASS | 无新增依赖 |

## Generated Artifacts

| Artifact | Path | Status |
|----------|------|--------|
| Implementation Plan | `plan.md` | ✅ Complete |
| Research | `research.md` | ✅ Complete (10 research items) |
| Data Model | `data-model.md` | ✅ Complete |
| Quickstart | `quickstart.md` | ✅ Complete |
| API Contracts | `contracts/api-contracts.md` | ✅ Complete |
| Component Contracts | `contracts/component-contracts.md` | ✅ Complete |
| Tasks | `tasks.md` | ✅ Pre-existing |
