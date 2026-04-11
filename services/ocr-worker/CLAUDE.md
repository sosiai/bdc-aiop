# OCR Worker

负责院内消费 MQ、调用 Ollama 推理并回传结果。

## 目录锚点

- `worker/consumer/`
- `worker/processor/`
- `worker/scheduler/`
- `worker/ollama/parsers/`

## 本地约束

- 部署在院内网络，按单向网络约束主动连接政务云侧能力
- 负责消费 `ocr.priority.*` 队列、处理重试与死信，不承载云端业务接口
- 解析器修改时要关注不同证照类型的结构差异与回写格式
- 涉及消费、回传、健康上报协议变更时，同时检查 `docs/06-detail-design/` 与 `docs/03-architecture/network-topology.md`

## 验证

- 流程变更后，至少验证任务消费、推理、结果回传与健康上报

全局约定见根目录 `CLAUDE.md`。
