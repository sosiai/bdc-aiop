# OCR API 服务

本服务负责 OCR 任务管理、模板管理、主数据管理。

## 启动命令

```bash
uv sync
uv run uvicorn app.main:app --reload --port 8001
```

## 关键目录

- `app/core/` - 配置、数据库、MQ Producer
- `app/systems/data_governance/` - OCR/模板/主数据模块

## 与其他服务的通信

- **接收**: archive-api 通过 MQ 发送的 OCR 任务
- **发送**: 通过 MQ 向 ocr-worker 分发任务
- **接收**: ocr-worker 通过 MQ 回传识别结果

**全局约定见根目录 CLAUDE.md**
