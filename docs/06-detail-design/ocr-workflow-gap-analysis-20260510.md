# OCR 数据治理作业流程（1-7步）现状对照与缺口整改清单（2026-05-10）

本文以“区县（division_id）隔离的数据治理 OCR 作业流程”为验收基线，对现有 bdc_aiop 实现进行逐步对照评估，并给出优先级整改建议。Step7（Oracle 治理库推送）当前按 TODO 处理，暂不落实现。

## 目标作业流程（概述）

1. 创建档案批次：业务数据来源导入（SQL / Excel）-> bdc_business_source
2. 获取档案并预处理：获取档案文件（登记类统一接口 / 非登记类区县自定义）-> PDF 转图、压缩增强 -> 对象存储 -> 记录 UUID
3. 创建 OCR 模板规则：批次 + 档案类型维度，测试后生效
4. 创建 OCR 任务：按 business_id + 档案类型 + 序号拆分最小单元；>10 页切片为多个子任务，通过 MQ 调度大模型
5. OCR 结果结构化解析：解析大模型 JSON -> 字段表 -> 排序合并为业务字段
6. 结果审阅：审阅工作台批量核验与提交
7. 推送治理库：将审阅确认数据写入登记系统 Oracle 治理库（TODO）

---

## Step 1：创建档案批次 + 业务数据导入（bdc_business_source）

### 已实现（SQL 数据源导入）

- archive-api 存在外部数据源 SQL 预览与导入能力：
  - `POST /batches/preview`：校验 SQL 别名、注入 division_id 过滤、预览与计数
  - `POST /batches/{batch_id}/import`：执行完整 SQL 并插入 `bdc_business_source`
- 关键实现：注入 division_id 过滤（避免跨区县数据混入）

### 缺口（Excel 导入缺失）

- 未发现 Excel 解析相关实现（openpyxl/pandas/xlsx 等依赖与代码均缺失）
- 结论：流程中“Excel 文件导入 bdc_business_source”当前不满足

### 整改建议

- 新增 Excel 导入接口（上传文件 -> 解析 -> 插入），字段规则与 SQL 导入对齐：
  - 必需：business_id/datasource/division_id/business_type
  - 可选：dyid/maintype_id/name/subtype_id/name/imgno/instid/img_urls 等（以表定义为准）
- 导入时强制使用“当前选中区县 division_id”写入，并对文件内 division 字段做忽略或一致性校验

---

## Step 2：获取档案并预处理

### 已实现（预处理主链路）

- archive-api 预处理服务支持：
  - PDF 多页转图片、压缩、上传对象存储
  - 输出多页路径（逗号拼接）与元信息（页数、策略等）
- 档案文件获取器为插件架构，支持 1100/2020/FTP/自定义扩展，并统一 fallback 到 1100 兜底

### 缺口/风险

- 流程要求的“裁剪/角度转正/deskew/清晰度增强”等策略在现有实现中不明显（目前以格式转换与压缩为主）
- “按档案类型关键词对目录/文件名进行匹配并归类到档案类型”的闭环仍需对照业务逻辑进一步确认（需结合 bdc_archive_type 关键词字段与生成档案过程验收）

### 整改建议

- 在 ImageCompressor 旁路增加可配置 deskew/rotate/crop/增强开关（默认关闭，按区县或批次启用）
- 明确“档案类型关键词匹配”落库字段与匹配日志，作为 Step2 验收项

---

## Step 3：创建 OCR 模板规则

### 已实现（模板/版本/激活版本选择）

- ocr-api 创建任务时会优先取“激活版本”，否则取“最新版本”
- 任务下发 payload 中包含模板版本的 output_schema（用于约束模型输出）

### 缺口（与目标 schema 要求不一致）

- 目标要求：schema 能表达分类结构（房屋/土地/权利人/权证及业务，对象数组等）
- 且每个字段必须包含：提示关键字名称、识别值、bbox、page
- 当前未形成“强约束 + schema 校验失败可定位”的闭环

### 整改建议

- 升级 output_schema：强制字段返回 prompt_keyword_name/recognized_value/bbox/page
- 回传后做 JSON schema 校验，失败写 parse_error（便于定位）

---

## Step 4：创建 OCR 任务与子任务拆分（>10页切片）

### 已实现（任务/子任务创建与 MQ 下发）

- ocr-api `POST /dg/ocr/tasks`：
  - 获取档案及 file_paths
  - 每个档案创建 1 个 subtask，并把该档案全部 file_paths 一次性下发至 MQ

### 重大缺口（未实现 10 页拆分）

- 目标要求：超过 10 张按 10 页切片生成多个子任务，并有清晰编号规则（如 *..._0..6*）
- 结论：当前不满足 Step4.2

### 整改建议（推荐在 ocr-api task 创建阶段完成）

- 对每个 archive 的 file_paths 按 10 张切片
- 每个切片创建一个 subtask：
  - subtask_no 加上 chunk_idx 后缀
  - payload 增加 page_from/page_to 或 page_numbers
- 任务统计字段与 progress 以 subtask 维度一致（必要时区分 archive_count 与 subtask_count）
- MQ schema 文档同步更新

---

## Step 5：结构化解析、排序与业务字段生成

### 已实现（通用字段解析/合并）

- parse_ocr_result_to_fields 能解析标准字段对象（value/bbox/page/confidence）
- merge_to_business_fields 能按模板 mapping 的 priority 选取候选值

### 缺口

- 业务字段分类（房屋/土地/权利人/权证及业务）未作为一等结构体现
- “提示关键字名称、识别值、bbox、page”的字段级元信息需要贯穿到合并产物与持久化
- 审阅域提出的“业务字段主行准确性聚合规则”需明确落在后端聚合逻辑或前端展示逻辑中，并保证一致性

### 整改建议

- 业务字段/模板映射引入 category 字段并驱动：
  - schema 结构（对象/数组）
  - 解析产物组织方式
  - 审阅 UI Tab 分类展示
- 排序规则分两层：
  - 业务字段排序（字段配置）
  - 来源行排序（mapping priority 或显式排序）

---

## Step 6：结果审阅（审阅工作台）

### 已实现（模型与接口雏形）

- ocr-api 存在审阅工作台相关 schemas，支持字段更新与批量提交

### 缺口（可用性与联动不完整）

- 前端存在筛选控件选中不回显、批次与档案类型联动不足、图片分页与按字段 page 定位不足等问题
- 且项目硬约束要求：控件统一 shadcn/ui；选择态与查询态解耦

### 整改建议

- 前端筛选控件全部统一 shadcn Select，实现受控 value 与 onValueChange
- 建立批次 -> 档案类型联动：选择批次后再查询该批次下可用档案类型
- 图片预览支持多页分页，并按字段 page 自动定位 + bbox 高亮联动
- 以 1440x900 单屏闭环作为验收（密度与可视字段数量）

---

## Step 7：推送治理库（Oracle）（TODO）

- 当前作为 TODO，不落实现
- 后续需要明确：
  - Oracle 表结构与字段契约
  - 幂等策略、失败重试、回滚方案、调度机制

---

## division_id 隔离与权限校验（横向要求）

- ocr-api 已通过 `x_division_ids` header 注入可访问区县列表，并在部分接口做 division_id 校验
- 风险：若历史数据存在 division_id 为 NULL，将导致响应模型校验失败（可能体现为 500）
- archive-api 当前未看到统一的 header 鉴权依赖，需要补齐或由网关统一鉴权后传透

整改方向：

- 数据治理相关接口（除系统管理模块外）全部：
  - 必须传 division_id
  - 必须校验用户是否拥有该 division_id
  - 查询必须按 division_id 过滤
- DB 侧保证：相关表 division_id 非空且创建时必填

---

## 近期优先级（建议）

P0（阻塞主流程）

- Excel 导入缺失（Step1）
- 子任务 10 页切片缺失（Step4）
- division_id 非空与鉴权一致性（避免 500/串区县）

P1（效率与质量）

- schema 强约束 + 校验闭环（Step3/5）
- 审阅工作台联动与分页定位（Step6）

P2（增强）

- 预处理策略增强（deskew/crop/增强）
- Oracle 推送（TODO）

