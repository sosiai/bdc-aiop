# Main API 服务

本服务部署于政务云，负责平台认证、RBAC权限管理、非OCR子系统（监控预警、工单、知识库等）。

## 启动命令

```bash
# 进入服务目录
cd services/main-api

# 安装依赖
uv sync

# 启动开发服务器
uv run uvicorn app.main:app --reload --port 8000

# 数据库迁移（仅本服务）
uv run alembic upgrade head
uv run alembic revision --autogenerate -m "描述"

# 运行测试
uv run pytest
```

## 关键目录

- `app/core/` - 配置、数据库、Redis、安全模块
- `app/platform/auth/` - JWT 认证
- `app/platform/rbac/` - 角色、权限、菜单管理
- `app/systems/` - 各业务子系统（monitoring/workorder/knowledge 等）
- `migrations/` - Alembic 数据库迁移（管理全库）

## 与其他服务的通信

- **提供**: REST API 供前端调用
- **认证**: 验证用户身份并颁发 Token
- **鉴权**: 校验请求权限
- **内部**: 不直接与其他后端服务通信（通过前端/API网关）

## API 路由前缀

- `/api/v1/auth` - 认证相关
- `/api/v1/admin` - 管理员功能
- `/api/v1/mon` - 监控预警
- `/api/v1/wo` - 工单管理
- `/api/v1/kb` - 知识库
- `/api/v1/bi` - 智能分析
- `/api/v1/hm` - 主机管理
- `/api/v1/dp` - 数据处理
- `/api/v1/wf` - 流程编排
- `/api/v1/tk` - 效率工具

**全局约定见根目录 CLAUDE.md**
