# 部署运维手册

## 文档信息

| 项 | 内容 |
|---|---|
| **版本** | 1.0 |
| **创建时间** | 2026-03-22 |

---

## 1. 环境概述

### 1.1 环境分类

| 环境 | 用途 | 部署位置 |
|------|------|----------|
| 开发环境 | 本地开发调试 | 本地 Docker |
| 测试环境 | 功能测试 | 政务云 |
| 预生产环境 | 灰度验证 | 政务云 |
| 生产环境 | 正式运行 | 政务云 + 院内 |

### 1.2 组件清单

| 组件 | 版本 | 说明 |
|------|------|------|
| PostgreSQL | 16+ | 主数据库 |
| Redis | 7 | 缓存 |
| RabbitMQ | 3.x | 消息队列 |
| MinIO | latest | 对象存储（开发） |
| Ollama | latest | 本地大模型 |

---

## 2. 政务云部署

### 2.1 Docker Compose 配置

```yaml
# compose.gov-cloud.yml
services:
  main-api:
    image: bdc-aiop/main-api:latest
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@postgres:5432/bdc_aiop
      - REDIS_URL=redis://redis:6379
      - RABBITMQ_URL=amqp://guest:guest@rabbitmq:5672

  archive-api:
    image: bdc-aiop/archive-api:latest
    ports:
      - "8001:8000"

  ocr-api:
    image: bdc-aiop/ocr-api:latest
    ports:
      - "8002:8000"

  postgres:
    image: postgres:16
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7

  rabbitmq:
    image: rabbitmq:3-management

volumes:
  postgres_data:
```

### 2.2 部署步骤

```bash
# 1. 拉取最新镜像
docker-compose -f compose.gov-cloud.yml pull

# 2. 执行数据库迁移
docker-compose -f compose.gov-cloud.yml exec main-api alembic upgrade head

# 3. 启动服务
docker-compose -f compose.gov-cloud.yml up -d

# 4. 检查服务状态
docker-compose -f compose.gov-cloud.yml ps
```

---

## 3. 院内部署

### 3.1 OCR Worker Docker Compose

```yaml
# compose.worker.yml
services:
  ocr-worker:
    image: bdc-aiop/ocr-worker:latest
    environment:
      - RABBITMQ_URL=amqp://guest:guest@rabbitmq:5672
      - OLLAMA_URL=http://ollama:11434
    volumes:
      - ./logs:/app/logs

  ollama:
    image: ollama/ollama:latest
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama

volumes:
  ollama_data:
```

### 3.2 部署步骤

```bash
# 1. 启动 Worker
docker-compose -f compose.worker.yml up -d

# 2. 检查 Worker 状态
docker-compose -f compose.worker.yml logs ocr-worker

# 3. 检查 Ollama 模型
curl http://localhost:11434/api/tags
```

---

## 4. 运维命令

### 4.1 日志查看

```bash
# 查看所有服务日志
make logs

# 查看指定服务日志
make logs s=main-api

# 实时跟踪日志
make logs s=main-api f=true
```

### 4.2 服务管理

```bash
# 停止所有服务
make dev-down

# 重启指定服务
make restart s=main-api

# 查看服务状态
docker-compose ps
```

### 4.3 数据库备份

```bash
# 备份数据库
docker-compose exec postgres pg_dump -U postgres bdc_aiop > backup_$(date +%Y%m%d).sql

# 恢复数据库
docker-compose exec -T postgres psql -U postgres bdc_aiop < backup_xxx.sql
```

---

## 5. 监控与告警

### 5.1 健康检查

```bash
# Main-API 健康检查
curl http://localhost:8000/health

# RabbitMQ 健康检查
curl http://localhost:15672/api/health

# Worker 心跳
curl http://localhost:8000/api/v1/worker/health
```

### 5.2 关键监控指标

| 指标 | 告警阈值 | 说明 |
|------|----------|------|
| API 响应时间 P95 | > 500ms | 性能告警 |
| 队列积压数 | > 1000 | 任务积压 |
| Worker 在线数 | < 1 | 服务异常 |
| OCR 成功率 | < 90% | 识别异常 |

---

## 6. 故障处理

### 6.1 常见问题

| 问题 | 可能原因 | 解决方案 |
|------|----------|----------|
| 服务无法启动 | 端口冲突 | 检查端口占用 |
| 数据库连接失败 | 网络不通 | 检查网络配置 |
| Worker 无法连接 MQ | RabbitMQ 不可达 | 检查网络和白名单 |
| OCR 识别失败 | Ollama 服务异常 | 重启 Ollama 服务 |

### 6.2 紧急回滚

```bash
# 回滚到上一版本
docker-compose -f compose.gov-cloud.yml pull
docker-compose -f compose.gov-cloud.yml up -d
```

---

## 7. 相关文档

| 文档 | 路径 |
|------|------|
| 网络拓扑 | `docs/03-architecture/network-topology.md` |
| 系统架构 | `docs/03-architecture/system-architecture.md` |

---

**文档版本**: 1.0
**创建时间**: 2026-03-22
