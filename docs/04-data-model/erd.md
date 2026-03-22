# 数据模型设计 - ER 图与设计原则

## 文档信息

| 项 | 内容 |
|---|---|
| **版本** | 3.0 |
| **创建时间** | 2026-03-17 |
| **更新时间** | 2026-03-19 |
| **数据库** | PostgreSQL 14+ (主库) + Oracle 11g (业务库同步) |

---

## 1. 设计原则

### 1.1 数据库兼容策略

- **主库**: PostgreSQL 14+ (OCR 平台专用)
- **从库**: Oracle 11g (不动产登记业务库，数据同步)
- **兼容方式**:
  - 应用层使用 SQLAlchemy ORM，统一数据访问
  - 避免使用 PostgreSQL 特有类型（如 JSONB 用 JSON 替代）
  - 时间戳统一用 `TIMESTAMP WITH TIME ZONE`
  - 自增主键用 `SEQUENCE`（Oracle 兼容）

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
    bdc_division ||--o{ bdc_user : "包含"
    bdc_division ||--o{ bdc_archive : "包含"
    bdc_division ||--o{ bdc_ocr_task : "包含"
    bdc_division ||--o{ bdc_business_source : "包含"

    bdc_user ||--o{ bdc_ocr_task : "创建"
    bdc_user ||--o{ bdc_ocr_template : "创建"
    bdc_user ||--o{ bdc_audit_log : "执行"

    bdc_archive_type ||--o{ bdc_archive : "分类"
    bdc_archive_type ||--o{ bdc_ocr_template : "定义"

    bdc_data_source ||--o{ bdc_data_source_sql : "包含"
    bdc_data_source ||--o{ bdc_archive_batch : "来源"
    bdc_data_source_sql ||--o{ bdc_archive_batch : "定义"

    bdc_archive_batch ||--o{ bdc_business_source : "包含"
    bdc_archive_batch ||--o{ bdc_archive : "包含"

    bdc_business_source ||--o{ bdc_archive : "所属"

    bdc_ocr_template ||--o{ bdc_archive : "关联"
    bdc_ocr_template ||--o{ bdc_ocr_task : "使用"
    bdc_ocr_template ||--o{ bdc_template_version : "包含版本"

    bdc_business_field ||--o{ bdc_template_field : "映射"
    bdc_ocr_template ||--o{ bdc_template_field : "包含"
    bdc_template_field ||--o{ bdc_ocr_return_field : "包含"

    bdc_ocr_task ||--o{ bdc_ocr_subtask : "包含"
    bdc_ocr_subtask ||--o{ bdc_ocr_result : "产生"

    bdc_archive ||--o{ bdc_ocr_result : "提取"
    bdc_archive ||--o{ bdc_archive_file : "包含"
```

---

## 3. 核心实体说明

### 3.1 区县与用户

| 实体 | 说明 | 关键关系 |
|------|------|----------|
| `bdc_division` | 区县表，存储区县信息 | 包含用户、档案、任务 |
| `bdc_user` | 用户表 | 关联区县、创建任务和模板 |
| `bdc_role` | 角色表 | RBAC 权限控制 |
| `bdc_user_division` | 用户-区县关联表 | 支持一用户多区县 |

### 3.2 数据源与档案

| 实体 | 说明 | 关键关系 |
|------|------|----------|
| `bdc_data_source` | 数据源配置表 | 按区县隔离，支持全局共享 |
| `bdc_data_source_sql` | SQL 模板表 | 关联数据源，支持动态 SQL |
| `bdc_archive_type` | 档案类型表 | 支持关键字匹配 |
| `bdc_archive_batch` | 档案批次表 | 基于 SQL 查询的批次 |
| `bdc_archive` | 档案表 | 核心业务表，按区县隔离 |
| `bdc_archive_file` | 档案文件表 | 一页一个记录 |
| `bdc_business_source` | 业务来源表 | 档案所属业务对象维度 |

### 3.3 模板与字段

| 实体 | 说明 | 关键关系 |
|------|------|----------|
| `bdc_business_field` | 业务字段表 | 支持枚举类型 |
| `bdc_ocr_template` | OCR 模板表 | 关联档案、含版本管理 |
| `bdc_template_version` | 模板版本表 | 完整快照存储 |
| `bdc_template_field` | 模板字段配置表 | 关联业务字段 |
| `bdc_ocr_return_field` | OCR 返回字段表 | 支持优先级配置 |

### 3.4 任务与结果

| 实体 | 说明 | 关键关系 |
|------|------|----------|
| `bdc_ocr_task` | OCR 任务表 | 主任务+子任务结构 |
| `bdc_ocr_subtask` | OCR 子任务表 | 对应单个档案文件 |
| `bdc_ocr_result` | OCR 结果表 | 含人工校验字段 |
| `bdc_field_conflict` | 字段冲突记录表 | 冲突仲裁审计 |

### 3.5 系统配置

| 实体 | 说明 |
|------|------|
| `bdc_interface_config` | 接口配置表 |
| `bdc_system_param` | 系统参数表 |
| `bdc_audit_log` | 操作日志表 |

---

## 4. 档案类型编码规范

```
MAINTENANCE_CONTRACT      - 买卖合同
REGISTRATION_APPLICATION  - 登记申请书
PROPERTY_CERTIFICATE      - 产权证
TAX_COMPLETION            - 契税完税凭证
LAND_CERTIFICATE          - 土地证
ID_CARD                   - 身份证
HOUSEHOLD_REGISTER        - 户口本
```

---

## 5. 数据来源类型编码

```
1100 - 登记系统（不动产主数据源）
2020 - 区县档案（区县档案数据源）
1910 - 治理库（数据治理数据源）
```

---

## 6. 索引策略

### 6.1 通用索引规则

1. **外键必建索引**: 所有 `xxx_id` 外键字段
2. **查询条件建索引**: `WHERE`, `ORDER BY`, `GROUP BY` 字段
3. **组合索引**: 多条件查询使用组合索引 (最左前缀原则)
4. **分区表**: 日志表、结果表按时间或区县分区
5. **唯一约束**: 业务唯一键使用唯一索引

### 6.2 关键表索引清单

| 表名 | 索引字段 | 索引类型 | 说明 |
|------|----------|----------|------|
| bdc_archive | business_id | BTREE | 按业务号查询 |
| bdc_archive | division_id, archive_type | BTREE | 区县 + 类型筛选 |
| bdc_archive | batch_id | BTREE | 按批次查询 |
| bdc_archive | datasource | BTREE | 按数据源查询 |
| bdc_archive | business_id, archive_type, datasource, archive_code | UNIQUE | 唯一约束 |
| bdc_business_source | batch_id, business_id, datasource | UNIQUE | 唯一约束 |
| bdc_ocr_result | business_id, field_name | BTREE | 字段值查询 |
| bdc_ocr_result | division_id, audit_status | BTREE | 待审核筛选 |
| bdc_ocr_subtask | task_id, status | BTREE | 任务进度统计 |
| bdc_audit_log | created_at | BTREE | 时间范围查询 |
| bdc_template_version | template_id, version | BTREE | 模板版本查询 |
| bdc_ocr_return_field | template_field_id, priority | BTREE | 字段优先级查询 |

---

## 7. 相关文档

- 表结构详细设计: `docs/04-data-model/table-spec.md`
- 字段映射逻辑: `docs/04-data-model/field-mapping-logic.md`
- 数据同步设计: `docs/04-data-model/table-spec.md#五数据同步设计`

---

**文档版本**: 3.0
**创建时间**: 2026-03-17
**最后更新**: 2026-03-19
