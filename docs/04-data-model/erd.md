# 数据模型设计 - ER 图与设计原则

## 文档信息

| 项 | 内容 |
|---|---|
| **版本** | 4.0 |
| **创建时间** | 2026-03-17 |
| **更新时间** | 2026-03-22 |
| **数据库** | PostgreSQL 16+ (主库) + Oracle 11g (业务库同步) |

---

## 1. 设计原则

### 1.1 数据库兼容策略

- **主库**: PostgreSQL 16+ (OCR 平台专用)
- **从库**: Oracle 11g (不动产登记业务库，数据同步)
- **兼容方式**:
  - 应用层使用 SQLAlchemy/SQLModel ORM，统一数据访问
  - 避免使用 PostgreSQL 特有类型（如 JSONB 用 JSON 替代）
  - 时间戳统一用 `TIMESTAMP WITH TIME ZONE`
  - 主键使用 `BIGINT` + SEQUENCE（Oracle 兼容）

### 1.2 数据隔离策略

- **区县隔离字段**: 所有业务表必须包含 `division_id` (区县 ID)
- **权限控制**: 应用层自动注入 `WHERE division_id = :current_division`
- **共享数据**: 通过 `is_public` 字段标记全局共享数据

### 1.3 命名规范

- **表名**: 小写 + 下划线，`bdc_` 前缀 (不动产登记缩写)
- **字段名**: 小写 + 下划线
- **主键**: `id` (BIGINT, SEQUENCE)
- **外键**: `xxx_id` (引用表名形式)
- **审计字段**: `created_at`, `updated_at`, `created_by`, `updated_by`
- **所有字段必须有中文注释**

---

## 2. 核心实体 ER 图

```mermaid
erDiagram
    %% 区县与用户关系
    bdc_division ||--o{ bdc_user : "包含"
    bdc_division ||--o{ bdc_user_division : "关联"
    bdc_user ||--o{ bdc_user_division : "多区县"
    bdc_user ||--o{ bdc_role : "拥有角色"
    bdc_role ||--o{ bdc_role_permission : "拥有权限"
    bdc_permission ||--o{ bdc_role_permission : "被角色拥有"

    %% 区县与业务数据关系
    bdc_division ||--o{ bdc_archive : "包含"
    bdc_division ||--o{ bdc_ocr_task : "包含"
    bdc_division ||--o{ bdc_business_source : "包含"
    bdc_division ||--o{ bdc_business_field : "定义"
    bdc_division ||--o{ bdc_data_source : "配置"
    bdc_division ||--o{ bdc_ocr_template : "创建"

    %% 档案类型关系
    bdc_archive_type ||--o{ bdc_archive : "分类"
    bdc_archive_type ||--o{ bdc_ocr_template : "定义"
    bdc_archive_type ||--o{ bdc_data_source_sql : "关联"

    %% 数据源关系
    bdc_data_source ||--o{ bdc_data_source_sql : "包含"
    bdc_data_source ||--o{ bdc_archive_batch : "来源"
    bdc_data_source_sql ||--o{ bdc_archive_batch : "定义"

    %% 批次与档案关系
    bdc_archive_batch ||--o{ bdc_business_source : "包含"
    bdc_archive_batch ||--o{ bdc_archive : "包含"
    bdc_business_source ||--o{ bdc_archive : "所属"

    %% 档案与文件关系
    bdc_archive ||--o{ bdc_archive_file : "包含"

    %% 业务字段关系
    bdc_business_field ||--o{ bdc_template_field : "映射"

    %% OCR 模板关系
    bdc_ocr_template ||--o{ bdc_template_version : "包含版本"
    bdc_template_version ||--o{ bdc_template_field : "配置字段"
    bdc_template_field ||--o{ bdc_ocr_return_field : "包含"

    %% 模板验证关系
    bdc_ocr_template ||--o{ bdc_template_validation : "验证记录"
    bdc_archive ||--o{ bdc_template_validation : "用于验证"
    bdc_user ||--o{ bdc_template_validation : "执行"

    %% OCR 任务关系
    bdc_ocr_template ||--o{ bdc_ocr_task : "使用"
    bdc_template_version ||--o{ bdc_ocr_task : "使用版本"
    bdc_archive_batch ||--o{ bdc_ocr_task : "批量处理"
    bdc_user ||--o{ bdc_ocr_task : "创建"
    bdc_ocr_task ||--o{ bdc_ocr_subtask : "包含"

    %% OCR 子任务关系
    bdc_ocr_subtask ||--o{ bdc_archive : "处理"
    bdc_template_version ||--o{ bdc_ocr_subtask : "使用版本"
    bdc_ocr_subtask ||--o{ bdc_ocr_result : "产生"

    %% OCR 结果关系（重构后）
    bdc_ocr_result ||--o{ bdc_ocr_result_fields : "包含字段"
    bdc_ocr_result ||--o{ bdc_ocr_result_union : "合并结果"
    bdc_template_field ||--o{ bdc_template_field_mapping : "映射配置"

    %% OCR 结果关系（保留）
    bdc_archive ||--o{ bdc_ocr_result : "提取"
    bdc_template_version ||--o{ bdc_ocr_result : "使用版本"
    bdc_user ||--o{ bdc_ocr_result : "审核"

    %% 字段冲突关系
    bdc_business_source ||--o{ bdc_field_conflict : "产生"
    bdc_user ||--o{ bdc_field_conflict : "仲裁"

    %% 其他配置关系
    bdc_ocr_model ||--o{ bdc_ocr_template : "配置"
    bdc_prompt_template ||--o{ bdc_ocr_template : "使用"
    bdc_user ||--o{ bdc_audit_log : "产生"
```

---

## 3. 按服务分组的实体关系

### 3.1 main-api 负责的实体

```mermaid
erDiagram
    bdc_division ||--o{ bdc_user_division : "关联"
    bdc_user ||--o{ bdc_user_division : "多区县"
    bdc_role ||--o{ bdc_role_permission : "拥有"
    bdc_permission ||--o{ bdc_role_permission : "被拥有"

    bdc_division ||--o{ bdc_business_field : "定义"
    bdc_division ||--o{ bdc_archive_type : "定义"
    bdc_division ||--o{ bdc_data_source : "配置"
    bdc_data_source ||--o{ bdc_data_source_sql : "包含"
```

**实体清单**:
- `bdc_division` - 区县表
- `bdc_user` - 用户表
- `bdc_role` - 角色表
- `bdc_user_division` - 用户-区县关联表
- `bdc_permission` - 权限表
- `bdc_role_permission` - 角色-权限关联表
- `bdc_business_field` - 业务字段定义表
- `bdc_archive_type` - 档案类型表
- `bdc_data_source` - 数据源配置表
- `bdc_data_source_sql` - SQL 模板表
- `bdc_prompt_template` - 提示词模板表
- `bdc_ocr_model` - OCR 模型配置表
- `bdc_interface_config` - 接口配置表
- `bdc_system_param` - 系统参数表
- `bdc_audit_log` - 操作日志表

### 3.2 archive-api 负责的实体

```mermaid
erDiagram
    bdc_data_source ||--o{ bdc_archive_batch : "来源"
    bdc_data_source_sql ||--o{ bdc_archive_batch : "定义"
    bdc_archive_batch ||--o{ bdc_business_source : "包含"
    bdc_archive_batch ||--o{ bdc_archive : "包含"
    bdc_archive ||--o{ bdc_archive_file : "包含"
```

**实体清单**:
- `bdc_archive_batch` - 档案批次表
- `bdc_archive` - 档案表
- `bdc_archive_file` - 档案文件表（每页一个记录）
- `bdc_business_source` - 业务来源表

### 3.3 ocr-api 负责的实体

```mermaid
erDiagram
    bdc_ocr_template ||--o{ bdc_template_version : "包含版本"
    bdc_template_version ||--o{ bdc_template_field : "配置"
    bdc_business_field ||--o{ bdc_template_field : "映射"
    bdc_template_field ||--o{ bdc_ocr_return_field : "包含"

    bdc_ocr_template ||--o{ bdc_template_validation : "验证"
    bdc_archive ||--o{ bdc_template_validation : "验证用"

    bdc_ocr_template ||--o{ bdc_ocr_task : "使用"
    bdc_template_version ||--o{ bdc_ocr_task : "使用版本"
    bdc_archive_batch ||--o{ bdc_ocr_task : "批量"
    bdc_ocr_task ||--o{ bdc_ocr_subtask : "包含"
    bdc_ocr_subtask ||--o{ bdc_ocr_result : "产生"

    bdc_business_source ||--o{ bdc_field_conflict : "冲突"
```

**实体清单**:
- `bdc_ocr_template` - OCR 模板表
- `bdc_template_version` - 模板版本表
- `bdc_template_field` - 模板字段配置表
- `bdc_template_field_mapping` - 模板字段映射表（新增）
- `bdc_ocr_return_field` - OCR 返回字段配置表
- `bdc_template_validation` - 模板验证记录表
- `bdc_ocr_task` - OCR 主任务表
- `bdc_ocr_subtask` - OCR 子任务表
- `bdc_ocr_task_his` - OCR 历史任务表
- `bdc_ocr_subtask_his` - OCR 历史子任务表
- `bdc_ocr_result` - OCR 结果表（重构）
- `bdc_ocr_result_fields` - OCR 结果字段表（新增）
- `bdc_ocr_result_union` - OCR 结果合并表（新增）
- `bdc_field_conflict` - 字段冲突记录表

---

## 4. 核心实体说明

### 4.1 区县与用户模块

| 实体 | 说明 | 关键字段 | 所在服务 |
|------|------|----------|----------|
| `bdc_division` | 区县表，存储区县信息 | division_code, division_name, level | main-api |
| `bdc_user` | 用户表 | username, real_name, is_active | main-api |
| `bdc_role` | 角色表 | role_code, role_name, is_system | main-api |
| `bdc_user_division` | 用户-区县关联表 | user_id, division_id, role_id, is_primary | main-api |
| `bdc_permission` | 权限表 | perm_code, resource_type, action | main-api |
| `bdc_role_permission` | 角色-权限关联表 | role_id, permission_id | main-api |

**关键设计**:
- 支持一用户多区县（通过 `bdc_user_division` 关联）
- 支持主区县标记（`is_primary`）
- RBAC 权限控制（Role-Based Access Control）

### 4.2 数据源与档案模块

| 实体 | 说明 | 关键字段 | 所在服务 |
|------|------|----------|----------|
| `bdc_data_source` | 数据源配置表 | db_type, host, port, password_enc | main-api |
| `bdc_data_source_sql` | SQL 模板表 | source_type, sql_template | main-api |
| `bdc_archive_type` | 档案类型表 | match_keywords, match_logic, priority | main-api |
| `bdc_archive_batch` | 档案批次表 | batch_no, query_conditions | archive-api |
| `bdc_archive` | 档案表 | business_id, archive_type, file_status | archive-api |
| `bdc_archive_file` | 档案文件表 | file_uuid, page_number, is_preprocessed | archive-api |
| `bdc_business_source` | 业务来源表 | dyid, maintype_id, subtype_id | archive-api |

**关键设计**:
- 支持 1100/2020/1910 三类数据源
- 档案类型支持关键字匹配（`match_keywords` + `match_logic`）
- 档案文件按页存储，支持多页 PDF

### 4.3 业务字段与模板模块

| 实体 | 说明 | 关键字段 | 所在服务 |
|------|------|----------|----------|
| `bdc_business_field` | 业务字段表 | field_type, is_enum, enum_values | main-api |
| `bdc_ocr_template` | OCR 模板表 | status, output_schema, current_version | ocr-api |
| `bdc_template_version` | 模板版本表 | version, change_type, snapshot_data | ocr-api |
| `bdc_template_field` | 模板字段配置表 | field_priority, archive_type_priority | ocr-api |
| `bdc_ocr_return_field` | OCR 返回字段配置表 | field_label, json_key, priority | ocr-api |
| `bdc_template_validation` | 模板验证记录表 | satisfaction_rating, satisfaction_feedback | ocr-api |

**关键设计**:
- 两层优先级：关键字优先级（字段内）+ 档案类型优先级（字段间）
- 模板版本管理：支持版本回滚和对比
- 模板验证记录：保存验证流程和满意度反馈

### 4.4 任务与结果模块

| 实体 | 说明 | 关键字段 | 所在服务 |
|------|------|----------|----------|
| `bdc_ocr_task` | OCR 任务表 | task_type, status, progress | ocr-api |
| `bdc_ocr_subtask` | OCR 子任务表 | file_uuids, retry_count, queue_name | ocr-api |
| `bdc_ocr_task_his` | OCR 历史任务表 | archived_at | ocr-api |
| `bdc_ocr_subtask_his` | OCR 历史子任务表 | archived_at | ocr-api |
| `bdc_ocr_result` | OCR 结果表（原始JSON） | ocr_result_json, parse_status | ocr-api |
| `bdc_ocr_result_fields` | OCR 结果字段表 | field_key, field_category, parent_key | ocr-api |
| `bdc_ocr_result_union` | OCR 结果合并表 | business_field_id, field_value | ocr-api |
| `bdc_template_field_mapping` | 字段映射配置表 | source_field_key, priority | ocr-api |
| `bdc_field_conflict` | 字段冲突记录表 | conflict_values, selected_value | ocr-api |

**关键设计**:
- 主任务 + 子任务结构（子任务对应单个档案文件）
- 历史表用于归档超过 1 个月的数据
- 字段冲突记录支持仲裁审计
- 三层结果结构：原始JSON → 解析字段 → 合并结果

---

## 5. 关键业务流程数据流

### 5.1 模板验证流程

```
1. 选择/上传档案
   → bdc_archive / bdc_archive_file

2. 配置业务字段和 OCR 返回字段
   → bdc_template_field / bdc_ocr_return_field

3. 配置模型和提示词
   → bdc_ocr_model / bdc_prompt_template

4. 执行提取
   → bdc_template_validation (创建验证记录)
   → bdc_ocr_result (保存识别结果)

5. 保存模板
   → bdc_ocr_template / bdc_template_version
```

### 5.2 OCR 任务执行流程

```
1. 创建任务
   → bdc_ocr_task (主任务)
   → bdc_ocr_subtask (子任务，按档案拆分)

2. 执行任务
   → 发送 MQ 消息到 ocr-worker
   → bdc_ocr_subtask.status = PROCESSING

3. 保存原始结果
   → bdc_ocr_result (保存 OCR 原始 JSON)
   → bdc_ocr_result.parse_status = 'pending'

4. 字段解析
   → bdc_ocr_result_fields (解析为结构化字段)
   → bdc_ocr_result.parse_status = 'completed'

5. 优先级合并
   → bdc_ocr_result_union (合并为业务字段)
   → bdc_template_field_mapping (按优先级选择)

6. 审核
   → 自动审核 (置信度判断)
   → 人工审核 (字段修正)
   → bdc_ocr_result.audit_status

7. 数据同步
   → bdc_ocr_result_union 同步到 Oracle 业务库
```

---

## 6. 索引策略

### 6.1 通用索引规则

1. **外键必建索引**: 所有 `xxx_id` 外键字段
2. **查询条件建索引**: `WHERE`, `ORDER BY`, `GROUP BY` 字段
3. **组合索引**: 多条件查询使用组合索引（最左前缀原则）
4. **分区表**: 日志表、结果表按时间或区县分区
5. **唯一约束**: 业务唯一键使用唯一索引

### 6.2 关键表索引清单

| 表名 | 索引字段 | 索引类型 | 说明 |
|------|----------|----------|------|
| bdc_archive | business_id | BTREE | 按业务号查询 |
| bdc_archive | division_id, archive_type | BTREE | 区县 + 类型筛选 |
| bdc_archive | batch_id | BTREE | 按批次查询 |
| bdc_ocr_template | division_id, archive_type, status | BTREE | 模板查询 |
| bdc_template_version | template_id, version | UNIQUE | 版本唯一约束 |
| bdc_template_validation | template_id, created_at | BTREE | 验证记录查询 |
| bdc_ocr_task | division_id, status | BTREE | 任务列表查询 |
| bdc_ocr_subtask | task_id, status | BTREE | 任务进度统计 |
| bdc_ocr_result | subtask_id, field_name | BTREE | 结果查询 |
| bdc_ocr_result | business_id, field_name | BTREE | 业务字段查询 |
| bdc_field_conflict | business_id, field_name | BTREE | 冲突查询 |

---

## 7. 数据类型映射

### 7.1 PostgreSQL 到 Python/SQLModel 类型映射

| PostgreSQL | Python/SQLModel | 说明 |
|------------|-----------------|------|
| BIGINT | int | 主键、外键 |
| VARCHAR(n) | str | 字符串字段 |
| TEXT | str | 长文本（提示词、SQL） |
| BOOLEAN | bool | 布尔值 |
| INTEGER | int | 整数值 |
| NUMERIC(p,s) | Decimal | 金额、进度百分比 |
| JSON | Dict | JSON 数据（bbox、enum_values） |
| TIMESTAMP WITH TIME ZONE | datetime | 时间戳 |

### 7.2 JSON 字段规范

**field_bbox 格式**:
```json
{
  "x": 0.15,
  "y": 0.25,
  "width": 0.30,
  "height": 0.10,
  "page": 1
}
```

**enum_values 格式**:
```json
["房改房（成本价）", "房改房（优惠价）", "房改房（标准价）"]
```

**output_schema 格式**:
```json
{
  "name": "SchemaModel",
  "strict": true,
  "schema": {
    "type": "object",
    "properties": {...},
    "required": [...]
  }
}
```

---

## 8. 相关文档

- 表结构详细设计: `docs/04-data-model/table-spec.md`
- 字段映射逻辑: `docs/04-data-model/field-mapping-logic.md`
- 数据同步设计: `docs/04-data-model/table-spec.md#六数据同步设计`

---

**文档版本**: 4.0
**创建时间**: 2026-03-17
**最后更新**: 2026-03-22
