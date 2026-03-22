# 表结构详细设计

## 文档信息

| 项 | 内容 |
|---|---|
| **版本** | 3.0 |
| **创建时间** | 2026-03-17 |
| **更新时间** | 2026-03-19 |

---

## 一、系统管理模块

### 1.1 区县表 (bdc_division)

```sql
CREATE TABLE bdc_division (
    id              BIGINT PRIMARY KEY,
    division_code   VARCHAR(20) NOT NULL UNIQUE,
    division_name   VARCHAR(100) NOT NULL,
    parent_id       BIGINT REFERENCES bdc_division(id),
    level           INTEGER NOT NULL,
    is_active       BOOLEAN DEFAULT TRUE,
    sort_order      INTEGER DEFAULT 0,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

COMMENT ON TABLE bdc_division IS '区县表';
```

### 1.2 用户表 (bdc_user)

```sql
CREATE TABLE bdc_user (
    id              BIGINT PRIMARY KEY,
    username        VARCHAR(50) NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    real_name       VARCHAR(50) NOT NULL,
    email           VARCHAR(100),
    phone           VARCHAR(20),
    division_id     BIGINT REFERENCES bdc_division(id),
    role_id         BIGINT REFERENCES bdc_role(id),
    is_active       BOOLEAN DEFAULT TRUE,
    last_login_at   TIMESTAMP WITH TIME ZONE,
    last_login_ip   VARCHAR(45),
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_user_division ON bdc_user(division_id);

COMMENT ON TABLE bdc_user IS '用户表';
```

### 1.3 角色表 (bdc_role)

```sql
CREATE TABLE bdc_role (
    id              BIGINT PRIMARY KEY,
    role_code       VARCHAR(50) NOT NULL UNIQUE,
    role_name       VARCHAR(100) NOT NULL,
    description     TEXT,
    permissions     JSON NOT NULL DEFAULT '{}',
    is_system       BOOLEAN DEFAULT FALSE,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_role_code ON bdc_role(role_code);

COMMENT ON TABLE bdc_role IS '角色表';
COMMENT ON COLUMN bdc_role.permissions IS '权限配置 JSON';
```

### 1.4 用户-区县关联表 (bdc_user_division)

```sql
CREATE TABLE bdc_user_division (
    id              BIGINT PRIMARY KEY,
    user_id         BIGINT REFERENCES bdc_user(id) ON DELETE CASCADE,
    division_id     BIGINT REFERENCES bdc_division(id) ON DELETE CASCADE,
    role_id         BIGINT REFERENCES bdc_role(id),
    is_primary      BOOLEAN DEFAULT FALSE,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE (user_id, division_id)
);

CREATE INDEX idx_bdc_user_division_user ON bdc_user_division(user_id);
CREATE INDEX idx_bdc_user_division_division ON bdc_user_division(division_id);

COMMENT ON TABLE bdc_user_division IS '用户-区县关联表（支持一用户多区县）';
```

---

## 二、数据源管理模块

### 2.1 数据源配置表 (bdc_data_source)

```sql
CREATE TABLE bdc_data_source (
    id              BIGINT PRIMARY KEY,
    name            VARCHAR(100) NOT NULL,
    division_id     BIGINT REFERENCES bdc_division(id),
    is_public       BOOLEAN DEFAULT FALSE,
    db_type         VARCHAR(20) NOT NULL,
    host            VARCHAR(255) NOT NULL,
    port            INTEGER NOT NULL,
    database_name   VARCHAR(100) NOT NULL,
    username        VARCHAR(100) NOT NULL,
    password_enc    VARCHAR(500) NOT NULL,
    connection_url  VARCHAR(500),
    schema_name     VARCHAR(100),
    is_active       BOOLEAN DEFAULT TRUE,
    last_test_at    TIMESTAMP WITH TIME ZONE,
    last_test_status VARCHAR(20),
    created_by      BIGINT REFERENCES bdc_user(id),
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_data_source_division ON bdc_data_source(division_id);
CREATE INDEX idx_bdc_data_source_public ON bdc_data_source(is_public);

COMMENT ON TABLE bdc_data_source IS '数据源配置表';
COMMENT ON COLUMN bdc_data_source.db_type IS '数据库类型：ORACLE, POSTGRESQL, MYSQL, SQLSERVER';
COMMENT ON COLUMN bdc_data_source.is_public IS 'true=全局共享，false=区县私有';
```

### 2.2 数据源 SQL 模板表 (bdc_data_source_sql)

```sql
CREATE TABLE bdc_data_source_sql (
    id              BIGINT PRIMARY KEY,
    data_source_id  BIGINT REFERENCES bdc_data_source(id) ON DELETE CASCADE,
    source_type     VARCHAR(20) NOT NULL,
    archive_type    VARCHAR(50) NOT NULL,
    sql_template    TEXT NOT NULL,
    params_schema   JSON,
    result_schema   JSON,
    description     TEXT,
    is_active       BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_data_source_sql_source ON bdc_data_source_sql(data_source_id);
CREATE INDEX idx_bdc_data_source_sql_type ON bdc_data_source_sql(source_type, archive_type);

COMMENT ON TABLE bdc_data_source_sql IS '数据源 SQL 模板表';
COMMENT ON COLUMN bdc_data_source_sql.source_type IS '数据来源类型：1100-登记系统，2020-区县档案，1910-治理库';
```

---

## 三、档案文件模块

### 3.1 档案类型表 (bdc_archive_type)

```sql
CREATE TABLE bdc_archive_type (
    id              BIGINT PRIMARY KEY,
    type_code       VARCHAR(50) NOT NULL UNIQUE,
    type_name       VARCHAR(100) NOT NULL,
    category        VARCHAR(50),
    parent_code     VARCHAR(50),
    match_keywords  JSON,
    match_logic     VARCHAR(20) DEFAULT 'any',
    sort_order      INTEGER DEFAULT 0,
    is_active       BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_archive_type_code ON bdc_archive_type(type_code);

COMMENT ON TABLE bdc_archive_type IS '档案类型表（支持关键字匹配）';
COMMENT ON COLUMN bdc_archive_type.match_keywords IS '匹配关键字 JSON 数组，如 ["合同", "契约", "补充协议"]';
COMMENT ON COLUMN bdc_archive_type.match_logic IS '匹配逻辑：any=匹配任意，all=匹配全部';
```

### 3.2 档案批次表 (bdc_archive_batch)

```sql
CREATE TABLE bdc_archive_batch (
    id              BIGINT PRIMARY KEY,
    batch_no        VARCHAR(50) NOT NULL UNIQUE,
    batch_name      VARCHAR(200) NOT NULL,
    division_id     BIGINT REFERENCES bdc_division(id) NOT NULL,
    data_source_id  BIGINT REFERENCES bdc_data_source(id),
    data_source_sql_id BIGINT REFERENCES bdc_data_source_sql(id),
    source_type     VARCHAR(20) NOT NULL,
    archive_type    VARCHAR(50),
    query_conditions JSON,
    total_count     INTEGER DEFAULT 0,
    status          VARCHAR(20) DEFAULT 'PENDING',
    created_by      BIGINT REFERENCES bdc_user(id),
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_archive_batch_division ON bdc_archive_batch(division_id);
CREATE INDEX idx_bdc_archive_batch_status ON bdc_archive_batch(status);
CREATE INDEX idx_bdc_archive_batch_source_sql ON bdc_archive_batch(data_source_sql_id);

COMMENT ON TABLE bdc_archive_batch IS '档案批次表（基于 SQL 查询的档案批次）';
COMMENT ON COLUMN bdc_archive_batch.batch_name IS '批次名称，命名规则：区县简称_档案类型_数据源类型_创建日期_序号';
```

**批次名称命名规则**：
```
格式：{区县简称}_{档案类型}_{数据源类型}_{创建日期}_{序号}
示例：HD_MAINTENANCE_CONTRACT_1100_20260319_001
```

### 3.3 档案表 (bdc_archive)

```sql
CREATE TABLE bdc_archive (
    id              BIGINT PRIMARY KEY,
    business_id     VARCHAR(100) NOT NULL,
    business_type   VARCHAR(50) NOT NULL,
    division_id     BIGINT REFERENCES bdc_division(id) NOT NULL,
    archive_type    VARCHAR(50) NOT NULL,
    batch_id        BIGINT REFERENCES bdc_archive_batch(id),
    archive_code    VARCHAR(100),
    archive_title   VARCHAR(200),
    datasource      VARCHAR(20) NOT NULL,
    page_count      INTEGER DEFAULT 0,
    has_file        BOOLEAN DEFAULT FALSE,
    file_status     VARCHAR(20) DEFAULT 'PENDING',
    preprocess_fail_reason TEXT,
    source_data     JSON,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE (business_id, archive_type, datasource, archive_code)
);

CREATE INDEX idx_bdc_archive_business ON bdc_archive(business_id);
CREATE INDEX idx_bdc_archive_division ON bdc_archive(division_id);
CREATE INDEX idx_bdc_archive_type ON bdc_archive(archive_type);
CREATE INDEX idx_bdc_archive_batch ON bdc_archive(batch_id);
CREATE INDEX idx_bdc_archive_datasource ON bdc_archive(datasource);
CREATE INDEX idx_bdc_archive_file_status ON bdc_archive(file_status);

COMMENT ON TABLE bdc_archive IS '档案表（支持按批次、业务号、类别、数据源查询）';
COMMENT ON COLUMN bdc_archive.datasource IS '数据来源：1100-登记系统，2020-区县档案，1910-治理库';
```

### 3.4 档案文件表 (bdc_archive_file)

```sql
CREATE TABLE bdc_archive_file (
    id              BIGINT PRIMARY KEY,
    archive_id      BIGINT REFERENCES bdc_archive(id) ON DELETE CASCADE,
    file_uuid       VARCHAR(100) NOT NULL UNIQUE,
    file_name       VARCHAR(255) NOT NULL,
    file_path       VARCHAR(500),
    file_size       BIGINT,
    file_type       VARCHAR(50),
    page_number     INTEGER,
    width           INTEGER,
    height          INTEGER,
    dpi             INTEGER,
    is_preprocessed BOOLEAN DEFAULT FALSE,
    preprocess_params JSON,
    storage_location VARCHAR(50),
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_archive_file_archive ON bdc_archive_file(archive_id);
CREATE INDEX idx_bdc_archive_file_uuid ON bdc_archive_file(file_uuid);

COMMENT ON TABLE bdc_archive_file IS '档案文件表（一页一个记录）';
```

---

## 四、业务来源模块

### 4.1 业务来源表 (bdc_business_source)

```sql
CREATE TABLE bdc_business_source (
    id              BIGINT PRIMARY KEY,
    batch_id        BIGINT REFERENCES bdc_archive_batch(id) NOT NULL,
    business_id     VARCHAR(100) NOT NULL,
    business_type   VARCHAR(50) NOT NULL,
    datasource      VARCHAR(20) NOT NULL,
    dyid            VARCHAR(100),
    maintype_id     VARCHAR(50),
    maintype_name   VARCHAR(100),
    subtype_id      VARCHAR(50),
    subtype_name    VARCHAR(100),
    is_archive_gen  BOOLEAN DEFAULT FALSE,
    division_id     BIGINT REFERENCES bdc_division(id) NOT NULL,
    source_data     JSON,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE (batch_id, business_id, datasource)
);

CREATE INDEX idx_bdc_business_source_batch ON bdc_business_source(batch_id);
CREATE INDEX idx_bdc_business_source_business ON bdc_business_source(business_id);
CREATE INDEX idx_bdc_business_source_division ON bdc_business_source(division_id);
CREATE INDEX idx_bdc_business_source_datasource ON bdc_business_source(datasource);
CREATE INDEX idx_bdc_business_source_archive_gen ON bdc_business_source(is_archive_gen);

COMMENT ON TABLE bdc_business_source IS '业务来源表（档案所属业务对象维度信息）';
```

---

## 五、业务字段与模板模块

### 5.1 业务字段表 (bdc_business_field)

```sql
CREATE TABLE bdc_business_field (
    id              BIGINT PRIMARY KEY,
    field_code      VARCHAR(50) NOT NULL UNIQUE,
    field_name      VARCHAR(100) NOT NULL,
    field_type      VARCHAR(20) NOT NULL,
    field_category  VARCHAR(50),
    description     TEXT,
    validation_rule VARCHAR(500),
    example_value   VARCHAR(200),
    is_enum         BOOLEAN DEFAULT FALSE,
    enum_description TEXT,
    enum_values     JSON,
    division_id     BIGINT REFERENCES bdc_division(id),
    is_public       BOOLEAN DEFAULT TRUE,
    is_active       BOOLEAN DEFAULT TRUE,
    sort_order      INTEGER DEFAULT 0,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_business_field_division ON bdc_business_field(division_id);
CREATE INDEX idx_bdc_business_field_type ON bdc_business_field(field_type);
CREATE INDEX idx_bdc_business_field_enum ON bdc_business_field(is_enum);

COMMENT ON TABLE bdc_business_field IS '业务字段定义表（支持枚举类型）';
```

### 5.2 OCR 模板表 (bdc_ocr_template)

```sql
CREATE TABLE bdc_ocr_template (
    id              BIGINT PRIMARY KEY,
    template_name   VARCHAR(100) NOT NULL,
    division_id     BIGINT REFERENCES bdc_division(id) NOT NULL,
    archive_type    VARCHAR(50) NOT NULL,
    archive_id      BIGINT REFERENCES bdc_archive(id),
    is_public       BOOLEAN DEFAULT FALSE,
    status          VARCHAR(20) DEFAULT 'DRAFT',
    reference_file_uuid VARCHAR(100),
    ocr_model       VARCHAR(50),
    system_prompt   TEXT,
    user_prompt     TEXT,
    output_schema   JSON NOT NULL,
    current_version INTEGER DEFAULT 1,
    parent_id       BIGINT REFERENCES bdc_ocr_template(id),
    created_by      BIGINT REFERENCES bdc_user(id),
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_ocr_template_division ON bdc_ocr_template(division_id);
CREATE INDEX idx_bdc_ocr_template_archive_type ON bdc_ocr_template(archive_type);
CREATE INDEX idx_bdc_ocr_template_status ON bdc_ocr_template(status);
CREATE INDEX idx_bdc_ocr_template_archive ON bdc_ocr_template(archive_id);

COMMENT ON TABLE bdc_ocr_template IS 'OCR 模板表';
COMMENT ON COLUMN bdc_ocr_template.archive_id IS '关联档案 ID，用于模板验证界面';
COMMENT ON COLUMN bdc_ocr_template.output_schema IS '完整的 JSON Schema 定义';
```

### 5.3 模板版本表 (bdc_template_version)

```sql
CREATE TABLE bdc_template_version (
    id              BIGINT PRIMARY KEY,
    template_id     BIGINT REFERENCES bdc_ocr_template(id) ON DELETE CASCADE,
    version_number  VARCHAR(20) NOT NULL,
    version         INTEGER NOT NULL,
    change_type     VARCHAR(20),
    change_summary  TEXT,
    change_reason   TEXT,
    snapshot_data   JSON NOT NULL,
    created_by      BIGINT REFERENCES bdc_user(id),
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    is_active       BOOLEAN DEFAULT FALSE
);

CREATE INDEX idx_bdc_template_version_template ON bdc_template_version(template_id);
CREATE UNIQUE INDEX idx_bdc_template_version_unique ON bdc_template_version(template_id, version);
CREATE INDEX idx_bdc_template_version_active ON bdc_template_version(is_active);

COMMENT ON TABLE bdc_template_version IS 'OCR 模板版本表';
COMMENT ON COLUMN bdc_template_version.change_type IS '变更类型：major-字段增删，minor-配置调整，patch-修复性修改';
```

**版本号规则**：
- **major**: 字段增删（破坏性变更）
- **minor**: 配置调整（提示词、关键词）
- **patch**: 修复性修改

### 5.4 模板字段配置表 (bdc_template_field)

```sql
CREATE TABLE bdc_template_field (
    id              BIGINT PRIMARY KEY,
    version_id      BIGINT REFERENCES bdc_template_version(id) ON DELETE CASCADE,
    business_field_id BIGINT REFERENCES bdc_business_field(id),
    field_priority  INTEGER DEFAULT 0,
    is_required     BOOLEAN DEFAULT FALSE,
    sort_order      INTEGER DEFAULT 0,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE (version_id, business_field_id)
);

CREATE INDEX idx_bdc_template_field_version ON bdc_template_field(version_id);
CREATE INDEX idx_bdc_template_field_business ON bdc_template_field(business_field_id);

COMMENT ON TABLE bdc_template_field IS '模板字段配置表';
```

### 5.5 OCR 返回字段配置表 (bdc_ocr_return_field)

```sql
CREATE TABLE bdc_ocr_return_field (
    id              BIGINT PRIMARY KEY,
    template_field_id BIGINT REFERENCES bdc_template_field(id) ON DELETE CASCADE,
    field_name      VARCHAR(100) NOT NULL,
    json_key        VARCHAR(100) NOT NULL,
    priority        INTEGER NOT NULL,
    sort_order      INTEGER DEFAULT 0,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_ocr_return_field_template_field ON bdc_ocr_return_field(template_field_id);
CREATE INDEX idx_bdc_ocr_return_field_priority ON bdc_ocr_return_field(priority);

COMMENT ON TABLE bdc_ocr_return_field IS 'OCR 返回字段配置表（支持可编辑和新增）';
COMMENT ON COLUMN bdc_ocr_return_field.priority IS '优先级（数字越小优先级越高）';
```

---

## 六、OCR 任务模块

### 6.1 OCR 任务表 (bdc_ocr_task)

```sql
CREATE TABLE bdc_ocr_task (
    id              BIGINT PRIMARY KEY,
    task_no         VARCHAR(50) NOT NULL UNIQUE,
    division_id     BIGINT REFERENCES bdc_division(id) NOT NULL,
    task_type       VARCHAR(20) NOT NULL,
    task_mode       VARCHAR(20) NOT NULL,
    business_id     VARCHAR(100),
    batch_id        BIGINT REFERENCES bdc_archive_batch(id),
    archive_type    VARCHAR(50),
    template_id     BIGINT REFERENCES bdc_ocr_template(id),
    template_version_id BIGINT REFERENCES bdc_template_version(id),
    total_count     INTEGER DEFAULT 0,
    completed_count INTEGER DEFAULT 0,
    success_count   INTEGER DEFAULT 0,
    failed_count    INTEGER DEFAULT 0,
    cancelled_count INTEGER DEFAULT 0,
    status          VARCHAR(20) DEFAULT 'PENDING',
    progress        NUMERIC(5,2) DEFAULT 0,
    priority        INTEGER DEFAULT 0,
    speed_limit     INTEGER,
    scheduled_at    TIMESTAMP WITH TIME ZONE,
    started_at      TIMESTAMP WITH TIME ZONE,
    completed_at    TIMESTAMP WITH TIME ZONE,
    created_by      BIGINT REFERENCES bdc_user(id),
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_ocr_task_division ON bdc_ocr_task(division_id);
CREATE INDEX idx_bdc_ocr_task_status ON bdc_ocr_task(status);
CREATE INDEX idx_bdc_ocr_task_batch ON bdc_ocr_task(batch_id);
CREATE INDEX idx_bdc_ocr_task_created ON bdc_ocr_task(created_at);
CREATE INDEX idx_bdc_ocr_task_template_version ON bdc_ocr_task(template_version_id);

COMMENT ON TABLE bdc_ocr_task IS 'OCR 任务表';
COMMENT ON COLUMN bdc_ocr_task.task_type IS '任务类型：SINGLE-单个业务，BATCH-批量业务';
COMMENT ON COLUMN bdc_ocr_task.task_mode IS '任务模式：MANUAL-手动创建，AUTO-自动创建';
```

### 6.2 OCR 子任务表 (bdc_ocr_subtask)

```sql
CREATE TABLE bdc_ocr_subtask (
    id              BIGINT PRIMARY KEY,
    task_id         BIGINT REFERENCES bdc_ocr_task(id) ON DELETE CASCADE,
    subtask_no      VARCHAR(50) NOT NULL UNIQUE,
    business_id     VARCHAR(100) NOT NULL,
    archive_id      BIGINT REFERENCES bdc_archive(id),
    archive_type    VARCHAR(50) NOT NULL,
    template_version_id BIGINT REFERENCES bdc_template_version(id),
    file_uuids      TEXT,
    page_count      INTEGER DEFAULT 0,
    status          VARCHAR(20) DEFAULT 'PENDING',
    retry_count     INTEGER DEFAULT 0,
    max_retry       INTEGER DEFAULT 3,
    error_message   TEXT,
    queue_name      VARCHAR(100),
    queued_at       TIMESTAMP WITH TIME ZONE,
    started_at      TIMESTAMP WITH TIME ZONE,
    completed_at    TIMESTAMP WITH TIME ZONE,
    processing_time INTEGER,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_ocr_subtask_task ON bdc_ocr_subtask(task_id);
CREATE INDEX idx_bdc_ocr_subtask_business ON bdc_ocr_subtask(business_id);
CREATE INDEX idx_bdc_ocr_subtask_status ON bdc_ocr_subtask(status);
CREATE INDEX idx_bdc_ocr_subtask_queue ON bdc_ocr_subtask(queue_name);
CREATE INDEX idx_bdc_ocr_subtask_template_version ON bdc_ocr_subtask(template_version_id);

COMMENT ON TABLE bdc_ocr_subtask IS 'OCR 子任务表';
```

**任务状态机**：
```
PENDING → RUNNING → COMPLETED
              ↓
            PAUSED → RUNNING
              ↓
            FAILED → (重试) → PENDING
              ↓
            CANCELLED
```

---

## 七、OCR 结果模块

### 7.1 OCR 结果表 (bdc_ocr_result)

```sql
CREATE TABLE bdc_ocr_result (
    id              BIGINT PRIMARY KEY,
    subtask_id      BIGINT REFERENCES bdc_ocr_subtask(id) ON DELETE CASCADE,
    business_id     VARCHAR(100) NOT NULL,
    business_type   VARCHAR(50) NOT NULL,
    division_id     BIGINT REFERENCES bdc_division(id) NOT NULL,
    archive_id      BIGINT REFERENCES bdc_archive(id),
    archive_type    VARCHAR(50) NOT NULL,
    archive_file_uuids TEXT,
    archive_code    VARCHAR(100),
    template_version_id BIGINT REFERENCES bdc_template_version(id),
    ocr_result_json JSON NOT NULL,
    field_name      VARCHAR(100) NOT NULL,
    field_value     TEXT,
    field_source    VARCHAR(100),
    field_priority  INTEGER,
    field_bbox      JSON,
    field_page      INTEGER,
    audit_user_id   BIGINT REFERENCES bdc_user(id),
    audit_status    VARCHAR(20),
    audit_passed    BOOLEAN,
    audit_reject_reason TEXT,
    audit_at        TIMESTAMP WITH TIME ZONE,
    is_synced       BOOLEAN DEFAULT FALSE,
    synced_at       TIMESTAMP WITH TIME ZONE,
    sync_fail_reason TEXT,
    version         INTEGER DEFAULT 1,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_ocr_result_business ON bdc_ocr_result(business_id);
CREATE INDEX idx_bdc_ocr_result_division ON bdc_ocr_result(division_id);
CREATE INDEX idx_bdc_ocr_result_archive ON bdc_ocr_result(archive_id);
CREATE INDEX idx_bdc_ocr_result_field ON bdc_ocr_result(field_name);
CREATE INDEX idx_bdc_ocr_result_audit ON bdc_ocr_result(audit_status);
CREATE INDEX idx_bdc_ocr_result_sync ON bdc_ocr_result(is_synced);
CREATE INDEX idx_bdc_ocr_result_template_version ON bdc_ocr_result(template_version_id);

COMMENT ON TABLE bdc_ocr_result IS 'OCR 识别结果表';
```

### 7.2 字段冲突记录表 (bdc_field_conflict)

```sql
CREATE TABLE bdc_field_conflict (
    id              BIGINT PRIMARY KEY,
    business_id     VARCHAR(100) NOT NULL,
    division_id     BIGINT REFERENCES bdc_division(id) NOT NULL,
    field_name      VARCHAR(100) NOT NULL,
    conflict_values JSON NOT NULL,
    selected_value  TEXT NOT NULL,
    selected_source VARCHAR(100),
    select_reason   VARCHAR(50),
    manual_override BOOLEAN DEFAULT FALSE,
    override_user_id BIGINT REFERENCES bdc_user(id),
    audit_log       JSON,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_field_conflict_business ON bdc_field_conflict(business_id);
CREATE INDEX idx_bdc_field_conflict_field ON bdc_field_conflict(field_name);

COMMENT ON TABLE bdc_field_conflict IS '字段冲突记录表';
```

---

## 八、系统配置模块

### 8.1 接口配置表 (bdc_interface_config)

```sql
CREATE TABLE bdc_interface_config (
    id              BIGINT PRIMARY KEY,
    interface_code  VARCHAR(50) NOT NULL UNIQUE,
    interface_name  VARCHAR(100) NOT NULL,
    interface_type  VARCHAR(20) NOT NULL,
    endpoint_url    VARCHAR(500) NOT NULL,
    request_method  VARCHAR(10) DEFAULT 'POST',
    request_headers JSON,
    auth_type       VARCHAR(20),
    auth_config     JSON,
    timeout_seconds INTEGER DEFAULT 30,
    retry_count     INTEGER DEFAULT 3,
    is_active       BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_interface_config_code ON bdc_interface_config(interface_code);
CREATE INDEX idx_bdc_interface_config_type ON bdc_interface_config(interface_type);

COMMENT ON TABLE bdc_interface_config IS '接口配置表';
```

### 8.2 系统参数表 (bdc_system_param)

```sql
CREATE TABLE bdc_system_param (
    id              BIGINT PRIMARY KEY,
    param_key       VARCHAR(100) NOT NULL UNIQUE,
    param_value     TEXT NOT NULL,
    param_type      VARCHAR(20) DEFAULT 'STRING',
    description     TEXT,
    division_id     BIGINT REFERENCES bdc_division(id),
    is_public       BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_system_param_key ON bdc_system_param(param_key);

COMMENT ON TABLE bdc_system_param IS '系统参数表';
```

### 8.3 操作日志表 (bdc_audit_log)

```sql
CREATE TABLE bdc_audit_log (
    id              BIGINT PRIMARY KEY,
    user_id         BIGINT REFERENCES bdc_user(id),
    division_id     BIGINT REFERENCES bdc_division(id),
    operation       VARCHAR(50) NOT NULL,
    resource_type   VARCHAR(50) NOT NULL,
    resource_id     BIGINT,
    request_url     VARCHAR(500),
    request_method  VARCHAR(10),
    request_params  JSON,
    response_status INTEGER,
    error_message   TEXT,
    ip_address      VARCHAR(45),
    user_agent      VARCHAR(500),
    duration_ms     INTEGER,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_audit_log_user ON bdc_audit_log(user_id);
CREATE INDEX idx_bdc_audit_log_division ON bdc_audit_log(division_id);
CREATE INDEX idx_bdc_audit_log_operation ON bdc_audit_log(operation);
CREATE INDEX idx_bdc_audit_log_resource ON bdc_audit_log(resource_type, resource_id);
CREATE INDEX idx_bdc_audit_log_created ON bdc_audit_log(created_at);

COMMENT ON TABLE bdc_audit_log IS '操作日志表';
```

---

## 九、数据同步设计 (PostgreSQL → Oracle)

### 9.1 同步策略

- **实时同步**: OCR 结果审核通过后，触发同步
- **批量同步**: 定时任务批量同步未同步数据
- **失败重试**: 同步失败记录原因，支持手动重试
- **同步范围**: 仅同步业务相关表，不同步配置表

### 9.2 同步表映射

| PostgreSQL 表 | Oracle 表 | 同步方式 |
|---------------|-----------|----------|
| bdc_ocr_result | BDC_OCR_RESULT | 实时 + 批量 |
| bdc_field_conflict | BDC_FIELD_CONFLICT | 实时 |
| bdc_archive | BDC_ARCHIVE | 按需 |
| bdc_business_source | BDC_BUSINESS_SOURCE | 按需 |

---

**文档版本**: 3.0
**创建时间**: 2026-03-17
**最后更新**: 2026-03-19
