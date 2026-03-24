# Implementation Tasks: OCR模板验证界面

**Feature**: OCR模板验证界面
**Branch**: `002-ocr-template-validation`
**Date**: 2026-03-24
**Status**: Ready for Implementation
**Plan**: [plan.md](./plan.md) ✅ Complete

---

## 任务摘要

| 统计项 | 数量 |
|--------|------|
| **总任务数** | 92 |
| **P1 优先级** | 78 个任务 |
| **P2 优先级** | 14 个任务 |
| **可并行任务** | 24 个（标记 [P]）|
| **用户故事数** | 5 |
| **预计总工时** | ~130 小时 |

### 用户故事分布

| 用户故事 | 优先级 | 任务数 | 独立测试标准 |
|----------|--------|--------|--------------|
| US1 - 档案选择与预览 | P1 | 12 | 档案搜索、上传、分页、多页PDF预览 |
| US2 - OCR字段配置 | P1 | 10 | 字段选择、优先级排序、JSON Key生成 |
| US3 - OCR模型配置 | P1 | 8 | 模型选择、提示词生成、字数统计 |
| US4 - 实时识别 | P1 | 14 | 进度显示、结果渲染、标注联动、重试机制 |
| US5 - 模板保存 | P2 | 6 | 保存草稿/正式、版本管理、满意度反馈 |

---

## Phase 1: 项目设置

**目标**: 初始化项目结构和共享依赖

### 任务组 1.1: 共享包初始化

- [ ] T001 创建共享枚举文件 `packages/shared/bdc_aiop_shared/enums.py`，定义 15 个共享枚举
- [ ] T002 [P] 创建共享基础模型 `packages/shared/bdc_aiop_shared/models.py`，包含 BaseModel 和 TimestampMixin
- [ ] T003 [P] 创建共享 Schema `packages/shared/bdc_aiop_shared/schemas.py`，定义统一响应格式
- [ ] T004 [P] 创建 TypeScript 枚举文件 `packages/shared/types/enums.ts`，导出所有枚举供前端使用
- [ ] T005 配置共享包 `packages/shared/setup.py` 和 `pyproject.toml`，支持 pip install -e

### 任务组 1.2: 数据库迁移

- [ ] T006 创建 Alembic 迁移文件，生成 main-api 所需 15 个表（区县、用户、权限、业务字段、档案类型等）
- [ ] T007 [P] 创建 Alembic 迁移文件，生成 archive-api 所需 4 个表（档案批次、档案、档案文件、业务来源）
- [ ] T008 [P] 创建 Alembic 迁移文件，生成 ocr-api 所需 11 个表（模板、任务、结果、冲突等）
- [ ] T009 运行迁移命令 `uv run alembic upgrade head`，验证所有 30 个表创建成功

---

## Phase 2: 基础设施（阻塞所有用户故事）

**目标**: 建立所有用户故事共享的基础设施

### 任务组 2.1: Main-API 基础

- [ ] T010 创建 main-api 项目结构 `services/main-api/app/systems/data_governance/`
- [ ] T011 [P] 创建业务字段模型 `services/main-api/app/systems/data_governance/business_field/models.py`
- [ ] T012 [P] 创建业务字段 API `services/main-api/app/systems/data_governance/business_field/routes.py`，实现 CRUD 端点
- [ ] T013 [P] 创建档案类型模型和 API `services/main-api/app/systems/data_governance/archive_type/`
- [ ] T014 [P] 创建 OCR 模型配置 API `services/main-api/app/systems/data_governance/ocr_model/routes.py`，仅实现列表查询

### 任务组 2.2: Archive-API 基础

- [ ] T015 创建 archive-api 项目结构 `services/archive-api/app/systems/data_governance/archive/`
- [ ] T016 [P] 创建档案模型 `services/archive-api/app/systems/data_governance/archive/models.py`（Archive, ArchiveFile, ArchiveBatch）
- [ ] T017 [P] 创建档案查询 API `services/archive-api/app/systems/data_governance/archive/routes.py`，实现列表、详情、搜索
- [ ] T018 创建文件上传 API `services/archive-api/app/systems/data_governance/archive/upload.py`，支持 multipart/form-data
- [ ] T019 集成 MinIO/OSS 存储，实现文件上传和预签名 URL 生成

### 任务组 2.3: OCR-API 基础

- [ ] T020 创建 ocr-api 项目结构 `services/ocr-api/app/systems/data_governance/ocr/`
- [ ] T021 [P] 创建 OCR 模板模型 `services/ocr-api/app/systems/data_governance/ocr/models.py`（OCRTemplate, TemplateVersion, TemplateField, OCRReturnField）
- [ ] T022 [P] 创建模板管理 API `services/ocr-api/app/systems/data_governance/ocr/template_routes.py`，实现 CRUD
- [ ] T023 创建字段映射 API `services/ocr-api/app/systems/data_governance/ocr/field_routes.py`，支持两层优先级配置

### 任务组 2.4: OCR-Worker 基础

- [ ] T024 创建 ocr-worker 项目结构 `services/ocr-worker/worker/`
- [ ] T025 [P] 创建 RabbitMQ 消费者基类 `services/ocr-worker/worker/consumer/base.py`
- [ ] T026 [P] 创建三优先级消费者 `services/ocr-worker/worker/consumer/priority_consumers.py`（high/normal/low，对应 SC-012）
- [ ] T027 创建 Ollama 客户端 `services/ocr-worker/worker/ollama/client.py`，支持 Qwen2-VL 调用
- [ ] T028 创建结果发布器 `services/ocr-worker/worker/processor/result_publisher.py`，写入数据库和 MQ

### 任务组 2.5: 前端基础

- [ ] T029 创建前端项目结构 `frontend/src/systems/data_governance/template_validation/`
- [ ] T030 [P] 生成 API 客户端 `frontend/src/api/`（archive-api.ts, ocr-api.ts, main-api.ts）
- [ ] T031 [P] 创建类型定义 `frontend/src/systems/data_governance/template_validation/types/index.ts`
- [ ] T032 创建 Zustand Store `frontend/src/systems/data_governance/template_validation/stores/templateStore.ts`
- [ ] T033 创建工具函数 `frontend/src/systems/data_governance/template_validation/utils/`（pinyin.ts, promptGenerator.ts, bbox.ts）

### 任务组 2.6: RBAC 权限基础

- [ ] T034 [P] 在 main-api 创建权限模型 `services/main-api/app/platform/auth/models.py`，支持 `dg:template:*` 权限
- [ ] T035 [P] 创建权限检查中间件 `services/main-api/app/platform/rbac/middleware.py`，验证 template 相关权限
- [ ] T036 在 ocr-api 应用权限中间件，拦截所有 `/dg/ocr/templates/*` 和 `/dg/ocr/validations/*` 请求

### 任务组 2.7: 可观测性基础设施

- [ ] T037 [P] 在所有服务配置结构化日志（JSON格式），包含 trace_id、span_id、division_id（OB-001）
- [ ] T038 [P] 集成 OpenTelemetry SDK 到 ocr-api 和 ocr-worker（OB-002）
- [ ] T039 配置 OpenTelemetry Collector，支持 API → Worker → Ollama 全链路追踪（OB-002）
- [ ] T040 [P] 在 ocr-api 和 ocr-worker 添加 Prometheus 指标端点（OB-003）
- [ ] T041 实现 OCR 任务成功率、响应延迟（p50/p95/p99）、队列深度指标采集（OB-003）
- [ ] T042 配置 Prometheus AlertManager 告警规则：任务失败率 > 5%、响应延迟 p99 > 60s、队列积压 > 1000（OB-004）

---

## Phase 3: 用户故事 1 - 档案选择与预览

**故事目标**: 支持档案搜索、选择、上传和预览
**独立测试标准**: 档案搜索过滤、分页、文件上传、多页PDF预览
**依赖**: Phase 1, Phase 2

### US1 - 后端任务

- [ ] T043 [US1] 实现档案搜索端点 `GET /api/v1/dg/archive/archives`，支持业务号模糊搜索
- [ ] T044 [US1] [P] 实现档案文件列表端点 `GET /api/v1/dg/archive/archives/{id}/files`
- [ ] T045 [US1] [P] 实现文件预签名 URL 端点 `GET /api/v1/dg/archive/files/{uuid}/download`
- [ ] T046 [US1] 实现文件上传端点 `POST /api/v1/dg/archive/archives/upload`，验证文件类型和大小
- [ ] T047 [US1] 实现档案批次列表端点 `GET /api/v1/dg/archive/batches`，支持区县过滤

### US1 - 前端任务

- [ ] T048 [US1] 创建档案选择组件 `frontend/src/systems/data_governance/template_validation/components/ArchiveSelector.tsx`
- [ ] T049 [US1] [P] 创建文件上传组件，支持拖拽上传、文件验证、进度显示
- [ ] T050 [US1] 创建图片预览组件 `frontend/src/systems/data_governance/template_validation/components/ImagePreview.tsx`
- [ ] T051 [US1] 创建档案搜索 Hook `frontend/src/systems/data_governance/template_validation/hooks/useArchiveSearch.ts`
- [ ] T052 [US1] [P] 实现前端文件上传功能，调用后端上传 API

---

## Phase 4: 用户故事 2 - OCR字段配置与优先级管理

**故事目标**: 配置业务字段映射和OCR返回字段优先级
**独立测试标准**: 字段选择、优先级排序、JSON Key自动生成、赋值逻辑展示
**依赖**: Phase 1, Phase 2

### US2 - 后端任务

- [ ] T053 [US2] 实现业务字段列表端点 `GET /api/v1/dg/business-fields`，支持搜索过滤
- [ ] T054 [US2] 实现模板字段映射端点 `POST /api/v1/dg/ocr/templates/{id}/fields`
- [ ] T055 [US2] [P] 实现 OCR 返回字段端点 `POST /api/v1/dg/ocr/template-fields/{id}/ocr-fields`，支持优先级配置
- [ ] T056 [US2] [P] 实现字段优先级更新端点 `PUT /api/v1/dg/ocr/ocr-fields/{id}/priority`

### US2 - 前端任务

- [ ] T057 [US2] 创建字段配置组件 `frontend/src/systems/data_governance/template_validation/components/FieldConfigurator.tsx`
- [ ] T058 [US2] [P] 实现拼音转换工具 `frontend/src/systems/data_governance/template_validation/utils/pinyin.ts`
- [ ] T059 [US2] 创建字段映射 Hook `frontend/src/systems/data_governance/template_validation/hooks/useFieldMapping.ts`
- [ ] T060 [US2] [P] 实现优先级拖拽排序功能
- [ ] T061 [US2] [P] 实现 JSON Schema 实时预览组件

---

## Phase 5: 用户故事 3 - OCR模型与提示词配置

**故事目标**: 选择OCR模型、配置提示词、使用模板库
**独立测试标准**: 模型列表加载、提示词自动生成、字数统计、模板库功能
**依赖**: Phase 1, Phase 2, US2（需要字段配置完成才能生成提示词）

### US3 - 后端任务

- [ ] T062 [US3] 实现 OCR 模型列表端点 `GET /api/v1/dg/ocr-models`，返回可用模型
- [ ] T063 [US3] [P] 实现提示词模板列表端点 `GET /api/v1/dg/prompt-templates`，支持按档案类型筛选
- [ ] T064 [US3] [P] 实现提示词模板详情端点 `GET /api/v1/dg/prompt-templates/{id}`

### US3 - 前端任务

- [ ] T065 [US3] 创建模型设置组件 `frontend/src/systems/data_governance/template_validation/components/ModelSettings.tsx`
- [ ] T066 [US3] [P] 创建提示词模板库弹窗组件 `frontend/src/systems/data_governance/template_validation/components/PromptTemplateLibrary.tsx`
- [ ] T067 [US3] 实现提示词自动生成逻辑 `frontend/src/systems/data_governance/template_validation/utils/promptGenerator.ts`
- [ ] T068 [US3] [P] 创建模型配置 Hook `frontend/src/systems/data_governance/template_validation/hooks/useModelConfig.ts`

---

## Phase 6: 用户故事 4 - 实时识别与结果预览

**故事目标**: 执行OCR识别、显示进度、展示结果和标注
**独立测试标准**: 进度显示、结果渲染、表单/JSON视图切换、标注联动、重试机制
**依赖**: Phase 1, Phase 2, US1（需要已选档案）

### US4 - 后端任务

- [ ] T069 [US4] 实现模板验证启动端点 `POST /api/v1/dg/ocr/templates/{id}/validate`，创建 OCR 任务
- [ ] T070 [US4] [P] 实现验证状态查询端点 `GET /api/v1/dg/ocr/validations/{id}`，返回进度和状态
- [ ] T071 [US4] [P] 实现 OCR 结果查询端点 `GET /api/v1/dg/ocr/validations/{id}/results`，包含 bbox 坐标
- [ ] T072 [US4] 实现 OCR 处理器 `services/ocr-worker/worker/processor/ocr_processor.py`，调用 Ollama 并解析结果
- [ ] T073 [US4] [P] 实现多页 PDF 处理逻辑，拆分页面并行处理
- [ ] T074 [US4] [P] 实现结果 bbox 解析和存储

### US4 - 前端任务

- [ ] T075 [US4] 创建结果查看组件 `frontend/src/systems/data_governance/template_validation/components/ResultViewer.tsx`
- [ ] T076 [US4] [P] 实现图片标注叠加层，在预览图上显示红色框选标注
- [ ] T077 [US4] [P] 实现标注点击交互，点击标注高亮对应结果行
- [ ] T078 [US4] 创建 OCR 识别 Hook `frontend/src/systems/data_governance/template_validation/hooks/useOCRRecognition.ts`
- [ ] T079 [US4] [P] 实现 bbox 坐标转换工具，将相对坐标转为绝对像素

### US4 - 错误处理任务

- [ ] T080 [US4] 在 ocr-worker 实现自动重试机制，最多3次重试（SC-013）
- [ ] T081 [US4] 配置 OCR 识别超时限制为 60 秒（SC-014）
- [ ] T082 [US4] [P] 实现部分识别成功时的处理逻辑，空值字段标注为"empty"状态（SC-015）
- [ ] T083 [US4] 在前端实现识别失败的重试 UI，显示友好错误提示

---

## Phase 7: 用户故事 5 - 模板保存与验证反馈

**故事目标**: 保存模板为草稿或正式版本，提交满意度反馈
**独立测试标准**: 模板保存、版本管理、满意度提交
**依赖**: Phase 1, Phase 2, US2（需要字段配置）, US4（建议先验证再保存）

### US5 - 后端任务

- [ ] T084 [US5] 实现模板保存端点 `POST /api/v1/dg/ocr/templates` 和 `PUT /api/v1/dg/ocr/templates/{id}`
- [ ] T085 [US5] [P] 实现模板版本创建逻辑，保存时自动生成新版本
- [ ] T086 [US5] [P] 实现满意度反馈提交端点 `POST /api/v1/dg/ocr/validations/{id}/feedback`
- [ ] T087 [US5] [P] 实现模板列表查询端点 `GET /api/v1/dg/ocr/templates`，支持按状态和区县筛选

### US5 - 前端任务

- [ ] T088 [US5] 创建模板保存组件 `frontend/src/systems/data_governance/template_validation/components/TemplateSaver.tsx`
- [ ] T089 [US5] [P] 实现满意度验证表单，包含评分单选和意见输入
- [ ] T090 [US5] 创建模板管理 Hook `frontend/src/systems/data_governance/template_validation/hooks/useTemplate.ts`
- [ ] T091 [US5] [P] 实现草稿自动保存功能，每 30 秒自动保存到 localStorage

---

## Phase 8: 完善与跨领域关注

**目标**: 集成测试、性能优化、文档完善

### 任务组 8.1: 集成与路由

- [ ] T092 创建模板验证页面 `frontend/src/systems/data_governance/template_validation/pages/TemplateValidationPage.tsx`
- [ ] T093 [P] 配置 TanStack Router 路由 `frontend/src/routes/_layout/data-governance/template-validation.tsx`
- [ ] T094 [P] 添加侧边栏导航菜单项

### 任务组 8.2: 测试

- [ ] T095 编写后端单元测试，覆盖 main-api/archive-api/ocr-api 核心端点
- [ ] T096 [P] 编写前端组件测试，覆盖 ArchiveSelector、FieldConfigurator、ResultViewer
- [ ] T097 [P] 编写 Playwright E2E 测试，覆盖完整用户流程

### 任务组 8.3: 优化与文档

- [ ] T098 实现 OCR Worker 健康检查定时任务，每 30 秒发送心跳
- [ ] T099 [P] 添加 API 文档注释，生成 OpenAPI 规范
- [ ] T100 [P] 更新项目文档，补充部署和运维说明

---

## 依赖关系图

```
Phase 1 (设置)
    │
    ▼
Phase 2 (基础设施)
    │
    ├──► US1 (档案选择) ──┐
    │                      │
    ├──► US2 (字段配置) ───┼──► US3 (模型配置)
    │                      │
    ├──► US4 (实时识别) ◄──┤
    │                      │
    └──► US5 (模板保存) ◄──┘
                              │
                              ▼
                         Phase 8 (完善)
```

### 用户故事完成顺序

1. **US1** (档案选择与预览) - 可独立实现和测试
2. **US2** (OCR字段配置) - 可独立实现和测试
3. **US3** (OCR模型配置) - 依赖 US2（字段配置用于生成提示词）
4. **US4** (实时识别) - 依赖 US1（需要已选档案）
5. **US5** (模板保存) - 依赖 US2，可选依赖 US4

---

## 并行执行示例

### 示例 1: Phase 2 基础设施阶段

以下任务可并行执行：

```bash
# 终端 1: Main-API
T011 - 创建业务字段模型
T012 - 创建业务字段 API

# 终端 2: Archive-API
T016 - 创建档案模型
T017 - 创建档案查询 API

# 终端 3: OCR-API
T021 - 创建 OCR 模板模型
T022 - 创建模板管理 API

# 终端 4: OCR-Worker
T025 - 创建 MQ 消费者基类
T026 - 创建三优先级消费者

# 终端 5: 可观测性
T037 - 配置结构化日志
T038 - 集成 OpenTelemetry
```

### 示例 2: US1 + US2 并行开发

US1 和 US2 相互独立，可并行：

```bash
# 开发者 A: US1 (档案选择)
T043 - 档案搜索端点
T048 - ArchiveSelector 组件
T050 - ImagePreview 组件

# 开发者 B: US2 (字段配置)
T053 - 业务字段列表端点
T057 - FieldConfigurator 组件
T059 - 字段映射 Hook
```

### 示例 3: 前端组件并行开发

在 Store 和 API 客户端就绪后，前端组件可并行：

```bash
# 开发者 A
T048 - ArchiveSelector 组件

# 开发者 B
T057 - FieldConfigurator 组件

# 开发者 C
T065 - ModelSettings 组件

# 开发者 D
T075 - ResultViewer 组件
```

---

## MVP 范围建议

**最小可行产品**包含：

- Phase 1: 完整
- Phase 2: 仅支持 US1 和 US2 所需的基础表和 API
- Phase 3 (US1): 档案选择、搜索、上传、预览（不含多页 PDF）
- Phase 4 (US2): 字段选择、优先级配置、JSON Key 生成

**MVP 排除项**（后续迭代）：
- 多页 PDF 处理和分页
- OCR 实际识别（使用模拟数据）
- 提示词模板库
- 满意度反馈
- 自动保存
- 标注联动交互
- 可观测性基础设施
- RBAC 权限中间件

---

## 实现策略

1. **MVP 优先**: 先完成 Phase 1-4（US1 + US2），实现可演示的档案选择和字段配置
2. **增量交付**: 每个用户故事完成后可独立测试和演示
3. **前后端分离**: 后端 API 先完成，前端并行开发
4. **Mock 数据**: 在 OCR Worker 就绪前，使用 Mock 数据测试前端流程

---

## 宪章合规

所有任务遵守以下宪章规则：
- ✅ 完全通信隔离 (API/MQ only)
- ✅ 多租户隔离 (division_id)
- ✅ UUID 主键
- ✅ 软删除 (is_deleted + deleted_at)
- ✅ UTC 时间
- ✅ API 响应格式 `{ success, data, message, code }`
- ✅ 禁止引入新依赖

---

**文档版本**: 1.2
**最后更新**: 2026-03-24
**生成工具**: `/speckit.tasks`
**澄清记录**: 已整合 5 项澄清决策（RBAC权限、可观测性、规模、错误处理、冲突策略）
