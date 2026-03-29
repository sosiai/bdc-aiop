# Archive API

负责档案上传、预处理与发布 OCR 任务。

## 目录锚点

- `app/core/`
- `app/systems/data_governance/archive/`

## 本地约束

- 负责文件接入、预处理、存储，不承载 OCR 识别逻辑
- 文件统一写入 MinIO/OSS，不直接落业务文件到本地目录
- 通过 MQ 向 OCR 链路发布任务，跨服务交互不走直接 import
- 涉及上传、存储、消息体变更时，同时检查 `docs/06-detail-design/`

## 验证

- 接口或流程变更后，至少验证上传与任务发布链路

全局约定见根目录 `CLAUDE.md`。
