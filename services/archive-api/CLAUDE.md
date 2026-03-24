# Archive API 服务

本服务负责档案上传、预处理、发布 MQ 任务。

## 启动命令

```bash
uv sync
uv run uvicorn app.main:app --reload --port 8002
```

## 关键目录

- `app/core/` - 配置、数据库、存储、MQ Producer
- `app/systems/data_governance/archive/` - 档案管理模块

## 与其他服务的通信

- **接收**: 前端上传的档案文件
- **存储**: 文件上传至 MinIO/OSS
- **发送**: 通过 MQ 向 ocr-api 发送 OCR 任务

**全局约定见根目录 CLAUDE.md**
