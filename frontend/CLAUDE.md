# Frontend

React + Vite + TypeScript 前端应用。

## 目录锚点

- `src/platform/`
- `src/systems/`
- `src/routes/`

## 本地约束

- 菜单、导航、下拉选项与业务字典禁止硬编码，必须来自 API 或配置源
- 路由按 TanStack Router 组织，服务端数据获取优先使用 TanStack Query
- 交互控件统一使用 `src/components/ui/` 下的 shadcn/ui 封装；原生 `select/input/dialog` 仅允许作为临时调试手段，不得直接合入
- `Select` 类组件必须保持受控用法，`value` 与 `onValueChange` 对应同一状态源；需要显示稳定性时，可在组件内维护短生命周期 UI state，但 store 仍是单一业务真值
- API 返回的字典项如果存在 `code/name`、`id/label` 差异，必须在 hook/store 层完成映射，页面组件只消费稳定的展示值与提交值
- 显式查询页的筛选条件与查询行为分离：修改筛选值只更新状态，不自动触发查询、不自动重置其他筛选项
- 后端 Schema 变更后必须执行 `pnpm run generate-client`
- 涉及原型、交互或视觉实现时，优先查 `docs/02-design/`

## 验证

- 提交前至少执行 `pnpm build` 或 `pnpm type-check`

全局约定见根目录 `CLAUDE.md`。
