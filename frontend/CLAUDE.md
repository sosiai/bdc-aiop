# Frontend 前端

React + Vite + TypeScript + Shadcn/UI 前端应用。

## 启动命令

```bash
pnpm install
pnpm dev          # 开发服务器
pnpm build        # 生产构建
pnpm lint         # 代码检查
pnpm type-check   # 类型检查
pnpm run generate-client  # 生成 API 客户端（后端变更后执行）
```

## 关键目录

- `src/platform/` - 布局、公共组件、Hooks、Store、API Client
- `src/systems/` - 各子系统模块
- `src/routes/` - TanStack Router 路由

## 与服务端通信

- **API 调用**: 通过 TanStack Query 调用后端服务
- **文件上传**: 调用 archive-api
- **状态管理**: Zustand

**全局约定见根目录 CLAUDE.md**
