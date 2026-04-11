# 开发服务地址

本地开发服务（Docker Compose 启动后）：

| 服务 | 地址 | 说明 |
|------|------|------|
| **main-api** | http://localhost:8000 | 认证、RBAC API |
| **ocr-api** | http://localhost:8001 | OCR 任务管理 API |
| **frontend** | http://localhost:5173 | Vite 开发服务器 |
| **PostgreSQL** | localhost:5432 | 数据库 |
| **Redis** | localhost:6379 | 缓存 |
| **RabbitMQ** | http://localhost:15672 | MQ 管理界面 (guest/guest) |
| **MinIO Console** | http://localhost:9001 | 对象存储 (minioadmin/minioadmin) |

## 前端代理配置

Vite 代理配置在 `frontend/vite.config.ts`。所有 `/api/v1/*` 路径需确保有对应的代理转发规则指向正确的后端服务（main-api 8000 / ocr-api 8001）。
