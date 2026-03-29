# Frontend

React + Vite + TypeScript 前端应用。

## 目录锚点

- `src/platform/`
- `src/systems/`
- `src/routes/`

## 本地约束

- 菜单、导航、下拉选项与业务字典禁止硬编码，必须来自 API 或配置源
- 路由按 TanStack Router 组织，服务端数据获取优先使用 TanStack Query
- 后端 Schema 变更后必须执行 `pnpm run generate-client`
- 涉及原型、交互或视觉实现时，优先查 `docs/02-design/`

## 验证

- 提交前至少执行 `pnpm build` 或 `pnpm type-check`

全局约定见根目录 `CLAUDE.md`。
