# OCR Worker 服务

本服务部署于院内服务器，负责消费 MQ 任务、Ollama 本地推理、结果回传。

## 启动命令

```bash
# 本地开发
uv run python -m worker.main

# Docker 部署
docker compose -f compose.worker.yml up -d
```

## 关键目录

- `worker/consumer/` - 高/中/低优先级队列消费者
- `worker/processor/` - OCR 处理器、结果发布器、重试处理器
- `worker/scheduler/` - 定时任务、健康上报（30秒）
- `worker/ollama/parsers/` - 各类证照解析器

## 与其他服务的通信

- **消费**: 从 RabbitMQ 拉取 OCR 任务（单向：院内→政务云）
- **调用**: 本地 Ollama/Qwen2-VL 推理
- **回传**: 通过 HTTP API 向 ocr-api 回传结果

**全局约定见根目录 CLAUDE.md**
