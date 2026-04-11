# BDC-AIOP 核心宪章 (Constitution)

> **版本**: 1.5.0 | **状态**: 激活 (2026-03-25)

## 1. 事实源优先级

- 仓库规则以根目录 `CLAUDE.md` 为唯一事实源
- 进入 `frontend/` 或 `services/*/` 时，再读取对应局部 `CLAUDE.md`
- `docs/` 仅按需读取，不默认展开

## 2. 不可协商架构约束

- 服务间仅允许通过 REST API 或 RabbitMQ 通信，严禁跨服务直接 `import`
- 网络方向固定为：院内 `ocr-worker` 主动连接政务云，政务云不反向访问院内
- 所有业务表必须包含 `division_id`，应用层必须自动注入并过滤区县上下文
- 表主键必须使用自增整型，禁止使用 UUID 作为主键
- 软删除统一使用 `is_deleted` + `deleted_at`

## 3. 开发约束

- API 响应统一为 `{ "success": bool, "data": any, "message": str, "code": int }`
- 权限格式统一为 `{子系统}:{资源}:{操作}`
- 前端禁止硬编码菜单、导航、下拉选项与业务字典，必须来自 API 或配置源
- 后端 Schema 变更后，前端必须执行 `pnpm run generate-client`
- 新依赖必须先更新根目录 `CLAUDE.md` 或相关项目文档

## 4. Spec 工作流约束

- 功能开发遵循 spec -> plan -> tasks 的顺序
- 规格、计划、任务必须通过本宪章检查后再进入实现
- 变更完成后必须运行对应的测试、lint 或 type-check
