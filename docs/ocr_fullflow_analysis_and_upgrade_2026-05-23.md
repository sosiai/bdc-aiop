# OCR 全流程现状分析与改造记录（2026-05-23）

## 1. 当前项目 OCR 全流程现状分析

### 1.1 服务边界与模块

- `services/archive-api`：档案批次、档案、文件管理；文件预处理（PDF 转图、图片压缩）；外部档案源拉取。
- `services/ocr-api`：OCR 模板管理、任务创建、MQ 推送、结果消费、JSON 解析、结构化入库、审阅工作台。
- `services/ocr-worker`：消费 OCR 请求队列、调用模型（ollama/internal/ceyuan 等）、回传结果到结果队列。

### 1.2 核心代码路径

- 档案/文件获取与预处理
  - `services/archive-api/app/api/routes/archive.py`
  - `services/archive-api/app/core/file_fetcher.py`
  - `services/archive-api/app/core/preprocessor.py`
- OCR 任务创建与推送
  - `services/ocr-api/app/api/routes/tasks.py`
  - `services/ocr-api/app/core/mq.py`
- OCR 结果消费、解析与结构化保存
  - `services/ocr-api/app/core/mq_consumer.py`
  - `services/ocr-api/app/crud.py`（`update_subtask_from_worker_result` / `parse_and_merge_ocr_result`）
  - `services/ocr-api/app/services/field_mapping.py`
- Worker 执行
  - `services/ocr-worker/worker/consumer/__init__.py`
  - `services/ocr-worker/worker/processor/__init__.py`

### 1.3 当前链路（含本次补齐）

```mermaid
flowchart LR
    A[archive-api 档案/文件] --> B[ocr-api /dg/ocr/tasks/pipeline]
    B --> C[可选: 调 archive-api 预处理]
    C --> D[模板匹配 template_id 或 archive_type 自动匹配]
    D --> E[创建 OcrTask + OcrSubtask]
    E --> F[MQ publish ocr.priority.*]
    F --> G[ocr-worker 消费并调用模型]
    G --> H[MQ publish ocr.result]
    H --> I[ocr-api ResultConsumer]
    I --> J[更新 task/subtask 状态]
    I --> K[写入 bdc_ocr_result]
    I --> L[parse_and_merge_ocr_result]
    L --> M[bdc_ocr_result_fields / bdc_ocr_result_union]
    M --> N[retry-lookup / batch-retry-lookup]
    N --> O[回查业务库标准值 ori_field_value/is_same]
    O --> P[审阅与状态回写]
```

### 1.4 数据流与状态流

- 任务状态（`bdc_ocr_task.status`）：`PENDING -> PROCESSING -> COMPLETED/FAILED`
- 子任务状态（`bdc_ocr_subtask.status`）：`PENDING -> PROCESSING -> COMPLETED/FAILED`
- 结果解析状态（`bdc_ocr_result.parse_status`）：`pending -> completed/failed`
- 结构化结果：
  - 明细字段：`bdc_ocr_result_fields`
  - 合并字段：`bdc_ocr_result_union`
  - 标准值回查状态：`bdc_ocr_result.lookup_status`

### 1.5 明显缺口（改造前）

- 缺少统一“编排入口”将预处理 + 模板匹配 + 任务创建串成一个可测闭环。
- 自动模板匹配能力不足（主要依赖显式模板 ID）。
- 防重入能力不完整（同档案同模板重复提交缺少标准化处理）。
- 结果消费异常路径（消息结构异常/JSON 异常）需要独立回归用例。

---

## 2. 旧版 `bdc_ocr_v1.7` 可借鉴实现点

参考路径：`~/Documents/工作/不动产平台/项目资料/数据深度治理/project/bdc_ocr_v1.7`

重点参考文件：

- 档案文件与预处理：`src/services/file_service.py`、`src/services/upload_hd_image_service.py`
- OCR 任务调度/推送：`src/services/ocr_service.py`、`src/schedule/task_jobs.py`
- 结果消费：`src/services/ocr_result_consumer_service.py`
- JSON 解析/字段结构化：`src/utils/bdc_ocr_result_json_parser.py`、`src/services/bdc_ocr_result_fields_service.py`
- 模板/图像类型映射：`src/services/ocr_image_type_mapper.py`、`src/services/tt_ocr_image_type_mapper.py`
- 配置与 MQ 约束：`src/utils/config_validator.py`、`src/utils/rabbitmq_client.py`
- 测试/DDL/接口文档：
  - `tests/test_bdc_ocr_result_json_parser.py`
  - `tests/test_bdc_ocr_result_fields_service.py`
  - `sql/bdc_ocr_task_oracle.sql`
  - `docs/接口定义.md`

可复用思想（不直接照搬）：

- 以“状态机+批处理调度”驱动主流程，统一任务状态更新。
- 将“模板匹配/图像类型映射”与任务创建解耦成独立能力。
- 对 OCR JSON 做容错标准化，再进入字段映射与结构化存储。
- 通过 mock/测试数据固定外部依赖，保证流程可回归。

---

## 3. 当前项目改造方案与落地情况

### 3.1 迁移/重构/仅参考划分

- 应迁移（已落地）：
  - 全链路统一编排入口（单档案）：预处理 -> 匹配 -> 建任务 -> 推送。
  - 同档案同模板防重入查询与短路返回。
  - 消费端异常消息容错测试。
- 应重构（部分落地，持续中）：
  - 自动模板匹配策略从“仅 archive_type”演进为“archive_type + division + 权重规则”。
  - 结果消费后的异常闭环（解析失败补偿与重试策略）。
- 仅参考（未迁移）：
  - 旧版 Oracle 表结构、旧系统状态码语义、旧版定时作业实现细节。

### 3.2 本次已完成代码改动

- 新增编排入口：
  - `POST /dg/ocr/tasks/pipeline`
  - `POST /dg/ocr/tasks/pipeline/batch`
  - `POST /dg/ocr/tasks/results/{ocr_result_id}/retry-parse`
  - 文件：`services/ocr-api/app/api/routes/tasks.py`
  - 推送失败状态回写：MQ 推送失败时将 `subtask=FAILED`、`task=FAILED` 并记录错误信息，避免悬空 pending 任务
- 新增 archive-api 预处理调用：
  - `ArchiveApiClient.preprocess_archive`
  - 文件：`services/ocr-api/app/core/archive_client.py`
- 新增自动匹配与防重查询：
  - `find_template_for_archive_type`
  - `find_active_task_for_archive_template`
  - 文件：`services/ocr-api/app/crud.py`
- 新增编排请求模型：
  - `OcrPipelineCreate`
  - 文件：`services/ocr-api/app/schemas.py`
- 新增 OCR 标准值回查能力：
  - 规则表：`bdc_ocr_lookup_rule`
  - 补偿接口：
    - `POST /dg/ocr/tasks/results/{ocr_result_id}/retry-lookup`
    - `POST /dg/ocr/tasks/results/batch-retry-lookup`
    - `GET/POST/PUT /dg/ocr/lookup-rules`
  - 关键文件：
    - `services/ocr-api/app/api/routes/lookup_rules.py`
    - `services/ocr-api/app/core/external_db.py`
    - `services/ocr-api/app/crud.py`
    - `services/ocr-api/app/models.py`
    - `services/ocr-api/app/alembic/versions/013_add_ocr_lookup_rules.py`
  - 能力范围：
    - 解析完成后按规则从业务库回查标准值
    - 回填 `bdc_ocr_result_fields.ori_field_value/is_same`
    - 回填 `bdc_ocr_result_union.ori_field_value/is_same`
    - 支持 `exact/date/contains/enum` 比对
    - 支持 `business_id/bizid/dyid/imgno/archive_id` 作为回查键

---

## 4. 数据库与测试数据说明

- 本次已执行数据库结构变更，未执行数据删除操作。
- 结构变更前已完成整库备份：
  - 容器库备份：`/Users/chris/backups/bdc_postgres/bdc_aiop_pre_ocr_lookup_20260523_102947.sql.gz`
  - 测试实际连接库备份：`/Users/chris/backups/bdc_postgres/bdc_aiop_localhost_pre_ocr_lookup_20260523_103255.sql.gz`
- 本次新增结构：
  - `bdc_ocr_result.lookup_status / lookup_error / lookup_started_at / lookup_completed_at`
  - `bdc_ocr_lookup_rule`
- 迁移说明：
  - 仓库内已补 Alembic 文件：`services/ocr-api/app/alembic/versions/013_add_ocr_lookup_rules.py`
  - 由于当前库的 Alembic 链路与仓库 revision 不一致，实际测试库通过显式 DDL 落表：
    - `tmp/ocr_lookup_manual_migration.sql`
- 新增完整流程种子数据脚本（仅插入，不删除）：
  - `sql/ocr_fullflow_mock_seed.sql`
  - 覆盖：`bdc_archive_batch`、`bdc_archive`、`bdc_archive_file`、`bdc_ocr_template`、`bdc_template_version`、`bdc_ocr_task`、`bdc_ocr_subtask`、`bdc_ocr_result`、`bdc_ocr_result_fields`、`bdc_ocr_result_union`
- 执行前置约束：
  - 先做整库备份（必须）
  - 脚本仅使用 `INSERT ... ON CONFLICT DO NOTHING`，可重复执行
- 本次改造以现有表模型为基础：
  - 任务：`bdc_ocr_task` / `bdc_ocr_subtask`
  - 原始结果：`bdc_ocr_result`
  - 结构化结果：`bdc_ocr_result_fields` / `bdc_ocr_result_union`
- 测试数据构造方式：
  - 单元测试内通过 mock 对象构造（不依赖真实外部服务）。

---

## 5. Mock 接口与测试能力

### 5.1 Mock 边界

- archive-api：
  - `get_archive`
  - `preprocess_archive`
  - `get_archive_files`
- CRUD 查询/创建：
  - 模板匹配、版本查询、防重查询、任务创建
- MQ：
  - `publish_task`

### 5.2 自动化测试覆盖（新增）

- `services/ocr-api/tests/test_task_pipeline.py`
  - 正常流程
  - 模板未匹配
  - 文件预处理失败
  - OCR 推送失败
    - 断言失败状态回写（task/subtask）
  - 重复任务防重
  - `allow_reentry` 绕过去重
  - 档案无可用文件路径
  - 批次编排全成功
  - 批次编排部分失败（单档案失败不阻断其余档案）
- `services/ocr-api/tests/test_mq_consumer.py`
  - 结果消息 JSON 异常
  - 结果消息缺失关键字段（`subtask_id/status`）
  - 成功消息参数透传与 ack
  - 处理异常时 reject(requeue=True)
- `services/ocr-api/tests/test_pipeline_api_e2e_mock.py`
  - API 级 mock E2E：走真实路由 `/api/v1/dg/ocr/tasks/pipeline`，通过 `dependency_overrides` 和 mock 外部依赖验证入口到响应的全链路
  - API 级 mock E2E：走真实路由 `/api/v1/dg/ocr/tasks/pipeline/batch`，覆盖批次入口全成功与部分失败
- `services/ocr-api/tests/test_retry_api_e2e_mock.py`
  - API 级补偿链路测试：子任务重试成功/失败、任务级失败子任务批量重试
  - OCR 结果重解析补偿测试：结果不存在、重解析失败、重解析成功
  - OCR 标准值回查补偿测试：单条重试成功/失败、批量重试成功
- `services/ocr-api/tests/test_closed_loop_api_e2e_mock.py`
  - 闭环串联 API mock E2E：批次编排 -> 结果回写 -> 子任务重试 -> 结果重解析补偿 -> 标准值回查补偿
- `services/ocr-api/tests/test_real_db_retry_lookup_e2e.py`
  - 真实数据库 E2E：真实表插数 -> mock 外部业务库查询 -> `retry-lookup` -> `ori_field_value/is_same` 落表校验

### 5.3 已有测试可覆盖项（复用）

- JSON 解析、字段缺失容错、字段合并规则：
  - `services/ocr-api/tests/test_parse_and_merge.py`
  - `services/ocr-api/tests/test_field_mapping.py`

---

## 6. 端到端/回归测试命令与结果

执行时间：2026-05-23

1. 新增编排 + 消费容错用例

```bash
uv run --directory services/ocr-api python -m pytest tests/test_task_pipeline.py tests/test_mq_consumer.py -q
```

结果：`13 passed`

2. 扩展回归（解析、映射、验证 + 新增用例）

```bash
uv run --directory services/ocr-api python -m pytest tests/test_parse_and_merge.py tests/test_field_mapping.py tests/test_validations.py tests/test_task_pipeline.py tests/test_mq_consumer.py -q
```

结果：`42 passed`

3. 扩展回归 + API 级 mock E2E

```bash
uv run --directory services/ocr-api python -m pytest tests/test_parse_and_merge.py tests/test_field_mapping.py tests/test_validations.py tests/test_task_pipeline.py tests/test_mq_consumer.py tests/test_pipeline_api_e2e_mock.py -q
```

结果：`43 passed`

4. 扩展回归 + API 级 mock E2E + 重试补偿链路

```bash
uv run --directory services/ocr-api python -m pytest tests/test_parse_and_merge.py tests/test_field_mapping.py tests/test_validations.py tests/test_task_pipeline.py tests/test_mq_consumer.py tests/test_pipeline_api_e2e_mock.py tests/test_retry_api_e2e_mock.py -q
```

结果：`51 passed`

5. 扩展回归 + 闭环串联 API mock E2E

```bash
uv run --directory services/ocr-api python -m pytest tests/test_parse_and_merge.py tests/test_field_mapping.py tests/test_validations.py tests/test_task_pipeline.py tests/test_mq_consumer.py tests/test_pipeline_api_e2e_mock.py tests/test_retry_api_e2e_mock.py tests/test_closed_loop_api_e2e_mock.py -q
```

结果：`52 passed`

6. 真实数据库闭环 E2E（外部接口 mock）

```bash
uv run --directory services/ocr-api python -m pytest tests/test_fullflow_real_db_e2e.py -q
```

覆盖场景：
- 单档案全链路成功：任务创建 -> 推送 -> 结果回写 -> JSON 解析 -> 结构化落库 -> 状态回写
- 防重入与 `allow_reentry` 行为
- MQ 推送失败状态回写（task/subtask 失败落库）

结果：`3 passed`

7. OCR API 全量回归（含真实库闭环 E2E）

```bash
uv run --directory services/ocr-api python -m pytest tests -q
```

结果：`146 passed`

6.（可选）准备真实库联调前的 mock 测试数据

```bash
# 先整库备份后再执行以下 seed 脚本
docker exec -i bdc-postgres psql -U postgres -d bdc_aiop -v ON_ERROR_STOP=1 < sql/ocr_fullflow_mock_seed.sql
```

---

## 7. 后续待完成项（下一迭代）

- 增加“结果解析失败重试”与“推送失败补偿任务”机制。
- 增加基于 docker compose 的跨服务 mock E2E（archive-api + ocr-api + worker + rabbitmq）。
- 补齐流程状态看板级别测试（任务、子任务、解析状态一致性断言）。
