# BDC-AIOP

工作区 CLAUDE.md 已自动加载；`docs/` 按需读取，不默认展开。

## 项目事实

- 后端：FastAPI + SQLModel + Pydantic v2 + aio-pika + uv
- 前端：React 19 + Vite 7 + TypeScript 5.9 + Tailwind CSS 4 + shadcn/ui（Radix UI）+ TanStack Router/Query/Table + Zustand + pnpm
- 数据库：PostgreSQL 16+ + pgvector，迁移统一在 `services/main-api/migrations/`
- 基础设施：Redis、RabbitMQ、MinIO / OSS、Docker Compose

## 全局硬约束

- 服务间只能通过 REST API 或 MQ 通信，禁止直接 import 其他服务模块
- API 响应格式统一为 `{ "success": bool, "data": any, "message": str, "code": int }`
- 表主键使用自增整型，禁止使用 UUID 作为主键
- 软删除统一使用 `is_deleted` + `deleted_at`
- 时间统一 UTC
- 面积、金额等精度字段使用 `NUMERIC(12,4)`
- 权限格式统一为 `{子系统}:{资源}:{操作}`，例如 `dg:ocr:submit`
- 前端禁止硬编码菜单、导航、下拉和业务字典，必须来自 API 或配置源
- 前端表单与交互控件统一复用 `frontend/src/components/ui/` 下的 shadcn/ui 封装，禁止将线上实现替换为原生 HTML 控件作为长期方案
- 筛选条件、字典项与展示文案的 `label/value` 归一化在数据层或 store 层处理，页面组件只负责受控展示与交互
- 显式点击查询的页面，筛选控件变更不得隐式触发查询或重置，避免选择态与查询态耦合
- 后端 Schema 变更后，前端必须执行 `pnpm run generate-client`
- 使用 docker-compose 部署容器
- 同一文件在会话内只读一次，后续引用已读内容，不重复读取
- 读大文件时使用 offset/limit 只读需要的部分
- Bash 命令输出过长时加 | head -50 或 | tail -50 截断，避免大量日志进入上下文
- 日志类输出优先写入文件再按需读取片段

## 数据库安全约束

- 删除表或表数据前必须进行 review 确认，先说明操作目的、影响范围和回滚方案
- 禁止在未确认的情况下直接执行 DROP、DELETE、TRUNCATE 等操作

## 参考文档

- MQ 队列和消息约定：`docs/06-detail-design/mq-message-schema.md`
- 需要设计细节时，再按需查阅 `docs/`

---

## 编码行为准则

### 1. 编码前先思考

- 明确说明假设；有多种理解时列出来，不要默选
- 有更简单的方案时主动说；遇到不确定的地方先停下来问
- 禁止隐藏困惑或不确定性

### 2. 简洁优先

- 只写解决问题所需的最少代码，不写投机性功能
- 没有被要求的抽象、灵活性、配置项一律不加
- 200 行能写成 50 行的，重写

### 3. 外科手术式修改

- 只改必须改的，不"顺手优化"无关代码或注释
- 保持原有风格，即使你会换种写法
- 自己的改动产生的无用 import/变量/函数要清理；已有的死代码提出来但不删

### 4. 目标驱动执行

- 把任务转化为可验证的目标，再动手实现
- 多步任务先列计划再执行，每步说明验证方式
- 验证标准要具体，"让它跑起来"不算标准
