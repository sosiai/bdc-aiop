# Implementation Plan: OCR模板验证界面

**Branch**: `002-ocr-template-validation` | **Date**: 2026-03-26 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/002-ocr-template-validation/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

构建完整的 OCR 模板验证单页面界面，采用左侧配置面板（50%宽度）+ 右侧预览区域（50%宽度）的分屏布局。实现档案选择/上传、OCR字段配置与优先级管理、模型与提示词配置、实时识别与结果预览、模板保存与验证反馈的完整流程。

## Technical Context

**Language/Version**: Python 3.11+ (FastAPI后端), React 18 + TypeScript (前端)
**Primary Dependencies**: FastAPI, SQLModel, Pydantic v2, aio-pika, React 18, TanStack Router/Query/Table, Shadcn/UI, Tailwind CSS, Zustand
**Storage**: PostgreSQL 16+ (主数据), MinIO (对象存储), Redis (缓存)
**Testing**: pytest (后端), Vitest (前端)
**Target Platform**: Linux server (后端API), Web browser (前端)
**Project Type**: web-service + frontend (Web应用)
**Performance Goals**: 识别响应 <30s (单页), 页面切换 <1s, 自动保存 100% 成功率
**Constraints**: 档案文件 ≤20MB, JPG/PNG/PDF格式, 提示词 ≤5000字, 图片缩放 25%-200%
**Scale/Scope**: 5+ 区县隔离, 1000+ 验证任务/日, 50+ 同时在线用户

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Notes |
|------|--------|-------|
| 服务隔离: REST API 或 RabbitMQ | ✅ PASS | OCR-API 暴露 REST API 给前端，Worker 通过 MQ 接收任务 |
| 区县上下文: `division_id` 注入与过滤 | ✅ PASS | 所有业务表包含 division_id，前端 API 请求携带区县上下文 |
| 主键策略: 自增整型，无 UUID | ✅ PASS | 使用 SQLModel AutoIncrement |
| 软删除: `is_deleted` + `deleted_at` | ✅ PASS | 所有业务表使用软删除 |
| API 响应: `{success, data, message, code}` | ✅ PASS | 前端使用 ApiResponse 封装 |
| 权限格式: `{子系统}:{资源}:{操作}` | ✅ PASS | `dg:template:view/create/edit/delete/validate` |
| 前端无硬编码: 菜单/导航/下拉 | ✅ PASS | 前端从 API 获取菜单和业务字典 |

## Project Structure

### Documentation (this feature)

```text
specs/002-ocr-template-validation/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
│   └── api-contracts.md
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
services/ocr-api/          # OCR API 后端
├── app/
│   ├── api/routes/       # API 路由
│   │   ├── templates.py  # 模板 CRUD
│   │   ├── tasks.py      # OCR 任务
│   │   └── validations.py# 验证反馈
│   ├── models.py         # SQLModel 模型
│   ├── schemas.py        # Pydantic 请求/响应
│   └── crud.py           # 数据库操作
services/ocr-worker/       # OCR Worker 后端
├── app/
│   └── worker.py         # 任务处理器
services/archive-api/      # 档案 API
frontend/                 # React 前端
├── src/
│   ├── systems/data_governance/template/  # 模板验证模块
│   │   ├── components/     # UI 组件
│   │   ├── hooks/         # 自定义 hooks
│   │   ├── stores/        # Zustand stores
│   │   ├── api/           # API 客户端
│   │   └── pages/         # 页面组件
│   └── routeTree.gen.ts   # 路由树
```

**Structure Decision**: Web application with React frontend + FastAPI backend. OCR-API handles template CRUD and task creation; OCR-Worker processes OCR tasks via RabbitMQ; Frontend uses TanStack Query for data fetching and Zustand for local state.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

无违规项。本功能遵循宪章所有约束。

---

## Phase 1 Summary: Design Complete

### Design Artifacts Generated

| Artifact | Status | Path |
|----------|--------|------|
| research.md | ✅ Complete | `specs/002-ocr-template-validation/research.md` |
| data-model.md | ✅ Complete | `specs/002-ocr-template-validation/data-model.md` |
| contracts/api-contracts.md | ✅ Complete | `specs/002-ocr-template-validation/contracts/api-contracts.md` |
| contracts/component-contracts.md | ✅ Complete | `specs/002-ocr-template-validation/contracts/component-contracts.md` |
| quickstart.md | ✅ Complete | `specs/002-ocr-template-validation/quickstart.md` |

### Constitution Check (Post-Design Re-evaluation)

| Gate | Status | Implementation Evidence |
|------|--------|--------------------------|
| 服务隔离: REST API 或 RabbitMQ | ✅ PASS | `services/ocr-api/` 暴露 REST API；`services/ocr-worker/` 通过 `aio-pika` 消费 RabbitMQ 队列 |
| 区县上下文: `division_id` 注入与过滤 | ✅ PASS | `data-model.md` 中所有实体包含 `divisionId`；前端 `useDistrictStore` 提供上下文注入 |
| 主键策略: 自增整型，无 UUID | ✅ PASS | 数据库迁移使用 `Integer` 主键，API 使用 `id: int` |
| 软删除: `is_deleted` + `deleted_at` | ✅ PASS | 所有模型定义包含 `is_deleted: bool = False` 和 `deleted_at: datetime \| None = None` |
| API 响应: `{success, data, message, code}` | ✅ PASS | API contracts 定义 `ApiResponse<T>` 统一封装 |
| 权限格式: `{子系统}:{资源}:{操作}` | ✅ PASS | `dg:template:view/create/edit/delete/validate` |
| 前端无硬编码: 菜单/导航/下拉 | ✅ PASS | 前端通过 `useMenuStore`、`useDistrictStore` 从 API 获取 |

### Key Technical Decisions (from research.md)

| Category | Decision | Library/Pattern |
|----------|----------|-----------------|
| State Management | Zustand | 轻量级，TypeScript 原生支持 |
| PDF Preview | react-pdf | 分页、缩放、文本选择 |
| Image Annotation | Custom SVG Overlay | 轻量级，完全可控 |
| Drag & Drop | @dnd-kit | 无障碍支持 |
| Form Validation | React Hook Form + Zod | 高性能，运行时类型安全 |
| Auto-save | Debounce + localStorage | 每30秒防抖保存 |
| Pinyin Generation | pinyin-pro | 多音字处理 |
| Prompt Generation | Template-based | 动态生成 |
| API Polling | TanStack Query | 内置轮询和缓存 |

### Next Step

运行 `/speckit.tasks` 生成任务清单，开始 Phase 2 实现。
