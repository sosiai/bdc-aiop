# Quick Start: OCR模板验证界面

**Feature**: OCR模板验证界面
**Date**: 2026-03-22

---

## Prerequisites

- Node.js 18+ with pnpm
- Backend services running (ocr-api, archive-api)
- Development environment: `make dev-up`

---

## Setup

### 1. Install Dependencies

```bash
cd frontend
pnpm install
```

### 2. Configure Environment

Create `.env.local` if not exists:

```bash
VITE_API_BASE_URL=http://localhost:8000
VITE_OCR_API_URL=http://localhost:8001
```

### 3. Start Development Server

```bash
pnpm dev
```

Access at: http://localhost:5173

---

## Development Workflow

### Component Development

```bash
# Watch mode for TypeScript type checking
pnpm type-check --watch

# Run tests
pnpm test

# Run specific test
pnpm test -- FieldConfigurator.test.tsx
```

### API Integration

1. Ensure backend services are running:
   ```bash
   make dev-up
   ```

2. Check service health:
   - ocr-api: http://localhost:8001/health
   - archive-api: http://localhost:8002/health

3. Generate API client (if backend schema changed):
   ```bash
   pnpm run generate-client
   ```

---

## Testing

### Unit Tests

```bash
# Run all tests
pnpm test

# Run with coverage
pnpm test --coverage

# Run in watch mode
pnpm test --watch
```

### E2E Tests

```bash
# Run Playwright tests
pnpm test:e2e

# Run in headed mode
pnpm test:e2e --headed

# Run specific test
pnpm test:e2e -- template-validation.spec.ts
```

### Manual Testing Checklist

- [ ] 档案搜索和选择
- [ ] 文件上传（JPG/PNG/PDF）
- [ ] 多页PDF预览和分页
- [ ] 业务字段搜索和选择
- [ ] OCR字段配置和优先级调整
- [ ] JSON Key自动生成
- [ ] 提示词自动生成
- [ ] 字数统计
- [ ] 模板库功能
- [ ] 执行提取流程
- [ ] 进度显示
- [ ] 结果表单视图
- [ ] 结果JSON视图
- [ ] 原图标注显示
- [ ] 标注点击交互
- [ ] 图片缩放/旋转
- [ ] 模板保存
- [ ] 草稿自动保存和恢复
- [ ] 满意度反馈

---

## Project Structure

```
frontend/src/systems/data_governance/template_validation/
├── components/
│   ├── ArchiveSelector.tsx
│   ├── FieldConfigurator.tsx
│   ├── ModelSettings.tsx
│   ├── ResultViewer.tsx
│   ├── TemplateSaver.tsx
│   ├── ImagePreview.tsx
│   └── PromptTemplateLibrary.tsx
├── hooks/
│   ├── useTemplateValidation.ts
│   ├── useArchiveSearch.ts
│   ├── useFieldMapping.ts
│   └── useOCRRecognition.ts
├── stores/
│   └── templateStore.ts
├── types/
│   └── index.ts
├── utils/
│   ├── pinyin.ts
│   └── promptGenerator.ts
└── index.tsx
```

---

## Common Commands

```bash
# Lint
pnpm lint

# Fix lint issues
pnpm lint --fix

# Format code
pnpm format

# Build for production
pnpm build

# Preview production build
pnpm preview
```

---

## Debugging

### VS Code Launch Configuration

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "type": "chrome",
      "request": "launch",
      "name": "Debug Template Validation",
      "url": "http://localhost:5173/template-validation",
      "webRoot": "${workspaceFolder}/frontend",
      "sourceMapPathOverrides": {
        "webpack:///src/*": "${webRoot}/src/*"
      }
    }
  ]
}
```

### Zustand DevTools

Store is configured with Redux DevTools extension support:

1. Install Redux DevTools browser extension
2. Open DevTools → Redux tab
3. Look for "TemplateStore"

### TanStack Query DevTools

Query DevTools are enabled in development mode:

- Floating button at bottom-right
- Shows active queries, cache, mutations

---

## Troubleshooting

### API Connection Issues

```bash
# Check if services are running
docker ps | grep api

# Check logs
make logs s=ocr-api
make logs s=archive-api
```

### CORS Errors

Ensure backend CORS config includes frontend origin:
```python
# ocr-api/app/core/config.py
CORS_ORIGINS = ["http://localhost:5173", "http://localhost:3000"]
```

### PDF Preview Not Working

PDF.js worker may need explicit configuration:
```typescript
import { pdfjs } from 'react-pdf';
pdfjs.GlobalWorkerOptions.workerSrc = '/pdf.worker.js';
```

### Build Errors

```bash
# Clear cache
rm -rf node_modules pnpm-lock.yaml
pnpm install

# Type check
pnpm type-check
```

---

## Next Steps

1. Review [spec.md](spec.md) for requirements
2. Review [data-model.md](data-model.md) for type definitions
3. Review [contracts/](contracts/) for API and component interfaces
4. Start implementing components following the task list
