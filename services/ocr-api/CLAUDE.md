# OCR API

负责 OCR 任务管理、模板管理与主数据管理。

## 目录锚点

- `app/core/`
- `app/systems/data_governance/`

## 本地约束

- 只处理 OCR 域逻辑，不承载平台认证与 RBAC
- 上游接收 archive-api 发布的任务，下游向 ocr-worker 分发任务
- 结果回写与任务状态流转应关注幂等性与重试影响
- 涉及模板、任务、结果消息体变更时，同时检查 `docs/05-api/` 与 `docs/06-detail-design/`

## 验证

- 接口或消息流变更后，至少验证任务创建、分发与结果回写链路

全局约定见根目录 `CLAUDE.md`。
