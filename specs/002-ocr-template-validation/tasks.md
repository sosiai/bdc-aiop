# Tasks: OCR模板验证界面 - 待开发项

**Feature**: OCR模板验证界面
**Branch**: `002-ocr-template-validation`
**Status**: 主要功能已完成，待完善剩余项
**Last Updated**: 2026-03-26

---

## 已完成功能 (参考)

以下功能已在 `aed34e7` 和 `87530a1` commit 中实现：

| 功能 | 位置 | 状态 |
|------|------|------|
| 模板验证页面 | `frontend/src/systems/data_governance/template/pages/TemplateValidationPage.tsx` | ✅ |
| 档案选择组件 | `frontend/src/systems/data_governance/template/components/ArchiveSelector.tsx` | ✅ |
| 字段配置组件 | `frontend/src/systems/data_governance/template/components/FieldConfiguration.tsx` | ✅ |
| 模型设置组件 | `frontend/src/systems/data_governance/template/components/ModelSettings.tsx` | ✅ |
| 结果查看组件 | `frontend/src/systems/data_governance/template/components/ResultViewer.tsx` | ✅ |
| 模板保存组件 | `frontend/src/systems/data_governance/template/components/TemplateSaver.tsx` | ✅ |
| OCR API 路由 | `services/ocr-api/app/api/routes/templates.py, tasks.py, validations.py` | ✅ |
| Archive API 路由 | `services/archive-api/app/api/routes/archive.py` | ✅ |
| Zustand Store | `frontend/src/systems/data_governance/template/stores/templateStore.ts` | ✅ |
| API 客户端 | `frontend/src/systems/data_governance/template/api/client.ts` | ✅ |

---

## 剩余待开发项

### 高优先级

#### T001 [P] 修复 OCR 任务中 archive-api 集成问题

**问题**: `services/ocr-api/app/api/routes/tasks.py` 第81行 TODO 标注
**描述**: 当前 OCR 任务创建时从 archive-api 获取档案列表是模拟的，需要对接真实 archive-api
**文件**: `services/ocr-api/app/api/routes/tasks.py`
**依赖**: archive-api 已完成

#### T002 [P] 实现 OCR Worker 任务处理器

**描述**: ocr-worker 需要实现真正的 Ollama 调用和结果处理
**文件**: `services/ocr-worker/` (目录存在但可能未完成)
**依赖**: OCR API 任务创建端点

#### T003 [P] 实现 Lightbox 图片预览组件

**描述**: 当前 ImagePreview 组件缺少 Lightbox 功能
**文件**: `frontend/src/systems/data_governance/template/components/ImagePreview.tsx`
**功能需求**:
- 点击缩略图弹屏预览
- ESC 键关闭
- 左右箭头分页切换
- 放大/缩小/旋转
- 下载功能 (MinIO Presigned URL)

#### T004 [P] 实现多页 PDF 缩略图导航

**描述**: 右侧图片预览区域下方显示页码导航方格
**文件**: `frontend/src/systems/data_governance/template/components/ImagePreview.tsx`
**功能需求**:
- 最多显示 20 页
- 超出时显示"加载更多"
- 点击跳转到对应页面

#### T005 [P] 实现图片缩放和旋转功能

**描述**: 图片预览支持缩放 (25%-200%) 和旋转 (90度顺时针)
**文件**: `frontend/src/systems/data_governance/template/components/ImagePreview.tsx`
**注意**: 缩放状态在页面切换时重置

---

### 中优先级

#### T006 [P] OCR 识别重试机制完善

**描述**: 实现 3 次自动重试 + 60 秒超时
**文件**: `services/ocr-worker/` 或 `services/ocr-api/app/api/routes/tasks.py`
**状态**: 可能部分实现

#### T007 [P] 实现部分识别成功处理逻辑

**描述**: 部分字段为空时标注为 "empty" 状态
**文件**: `services/ocr-api/app/schemas.py` 或 Worker

#### T008 [P] 前端满意度反馈表单

**描述**: US5 的满意度验证表单可能未完成
**文件**: `frontend/src/systems/data_governance/template/components/TemplateSaver.tsx`

#### T009 [P] 草稿自动保存功能

**描述**: 每 30 秒自动保存到 localStorage
**文件**: `frontend/src/systems/data_governance/template/stores/templateStore.ts`
**或**: `frontend/src/systems/data_governance/template/hooks/useTemplate.ts`

---

### 可观测性 (低优先级/待定)

#### T010 [P] 结构化日志配置

**描述**: JSON 格式日志，包含 trace_id, span_id, division_id
**文件**: 所有 services

#### T011 [P] OpenTelemetry 集成

**描述**: 全链路追踪 (API → Worker → Ollama)
**文件**: ocr-api, ocr-worker

#### T012 [P] Prometheus 指标采集

**描述**: OCR 任务成功率、响应延迟、队列深度
**文件**: ocr-api, ocr-worker

#### T013 [P] RBAC 权限中间件

**描述**: OCR-API 应用 `dg:template:*` 权限验证
**文件**: `services/main-api/app/platform/rbac/` 或 OCR-API deps

---

## 验证清单

运行以下命令验证功能是否正常：

```bash
# 1. 检查前端构建
cd frontend && pnpm build

# 2. 检查后端 API 启动
cd services/ocr-api && uv run fastapi dev app/main.py

# 3. 检查 Archive API 启动
cd services/archive-api && uv run fastapi dev app/main.py

# 4. 检查 OCR Worker 启动
cd services/ocr-worker && uv run python -m app.worker
```

---

## 快速修复任务列表

如果需要快速修复主要问题，建议按以下顺序：

1. **T001** - 修复 archive-api 集成 (阻塞任务创建)
2. **T002** - 完成 OCR Worker (阻塞实际识别)
3. **T003** - Lightbox 组件 (用户体验)
4. **T004** - 多页 PDF 导航 (用户体验)
5. **T005** - 图片缩放旋转 (用户体验)

---

**Generated**: 2026-03-26
**Note**: 主要功能已在 commit `87530a1` 中完成，此文档仅列出剩余待开发项
