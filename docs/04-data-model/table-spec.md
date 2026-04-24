# 表结构详细设计

## 文档信息

| 项 | 内容 |
|---|---|
| **版本** | 4.0 |
| **创建时间** | 2026-03-17 |
| **更新时间** | 2026-03-22 |

---

## 一、系统管理模块（main-api）

### 1.1 区县表 (bdc_division)

```sql
CREATE TABLE bdc_division (
    id                  BIGINT PRIMARY KEY,
    division_code       VARCHAR(20) NOT NULL UNIQUE,
    division_name       VARCHAR(100) NOT NULL,
    parent_id           BIGINT REFERENCES bdc_division(id),
    level               INTEGER NOT NULL DEFAULT 1,
    is_active           BOOLEAN DEFAULT TRUE,
    sort_order          INTEGER DEFAULT 0,
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

COMMENT ON TABLE bdc_division IS '区县表';
COMMENT ON COLUMN bdc_division.division_code IS '区县编码，如 HD';
COMMENT ON COLUMN bdc_division.division_name IS '区县名称，如 海淀区';
COMMENT ON COLUMN bdc_division.level IS '层级：1-市，2-区，3-街道';
```

### 1.2 用户表 (bdc_user)

```sql
CREATE TABLE bdc_user (
    id                  BIGINT PRIMARY KEY,
    username            VARCHAR(50) NOT NULL UNIQUE,
    password_hash       VARCHAR(255) NOT NULL,
    real_name           VARCHAR(50) NOT NULL,
    email               VARCHAR(100),
    phone               VARCHAR(20),
    avatar_url          VARCHAR(500),
    is_active           BOOLEAN DEFAULT TRUE,
    last_login_at       TIMESTAMP WITH TIME ZONE,
    last_login_ip       VARCHAR(45),
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_user_username ON bdc_user(username);

COMMENT ON TABLE bdc_user IS '用户表';
COMMENT ON COLUMN bdc_user.username IS '登录账号';
COMMENT ON COLUMN bdc_user.real_name IS '真实姓名';
```

### 1.3 角色表 (bdc_role)

```sql
CREATE TABLE bdc_role (
    id                  BIGINT PRIMARY KEY,
    role_code           VARCHAR(50) NOT NULL UNIQUE,
    role_name           VARCHAR(100) NOT NULL,
    description         TEXT,
    is_system           BOOLEAN DEFAULT FALSE,
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_role_code ON bdc_role(role_code);

COMMENT ON TABLE bdc_role IS '角色表';
COMMENT ON COLUMN bdc_role.is_system IS '是否系统内置角色';
```

### 1.4 用户-区县关联表 (bdc_user_division)

```sql
CREATE TABLE bdc_user_division (
    id                  BIGINT PRIMARY KEY,
    user_id             BIGINT NOT NULL REFERENCES bdc_user(id) ON DELETE CASCADE,
    division_id         BIGINT NOT NULL REFERENCES bdc_division(id) ON DELETE CASCADE,
    role_id             BIGINT REFERENCES bdc_role(id),
    is_primary          BOOLEAN DEFAULT FALSE,
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE (user_id, division_id)
);

CREATE INDEX idx_bdc_user_division_user ON bdc_user_division(user_id);
CREATE INDEX idx_bdc_user_division_division ON bdc_user_division(division_id);

COMMENT ON TABLE bdc_user_division IS '用户-区县关联表（支持一用户多区县）';
COMMENT ON COLUMN bdc_user_division.is_primary IS '是否主区县';
```

### 1.5 权限表 (bdc_permission)

```sql
CREATE TABLE bdc_permission (
    id                  BIGINT PRIMARY KEY,
    perm_code           VARCHAR(100) NOT NULL UNIQUE,
    perm_name           VARCHAR(100) NOT NULL,
    resource_type       VARCHAR(50) NOT NULL,
    action              VARCHAR(50) NOT NULL,
    description         TEXT,
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_permission_code ON bdc_permission(perm_code);

COMMENT ON TABLE bdc_permission IS '权限表';
COMMENT ON COLUMN bdc_permission.perm_code IS '权限编码，如 dg:ocr:submit';
COMMENT ON COLUMN bdc_permission.resource_type IS '资源类型，如 ocr、template';
COMMENT ON COLUMN bdc_permission.action IS '操作类型，如 create、read、update、delete';
```

### 1.6 角色-权限关联表 (bdc_role_permission)

```sql
CREATE TABLE bdc_role_permission (
    id                  BIGINT PRIMARY KEY,
    role_id             BIGINT NOT NULL REFERENCES bdc_role(id) ON DELETE CASCADE,
    permission_id       BIGINT NOT NULL REFERENCES bdc_permission(id) ON DELETE CASCADE,
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE (role_id, permission_id)
);

CREATE INDEX idx_bdc_role_permission_role ON bdc_role_permission(role_id);

COMMENT ON TABLE bdc_role_permission IS '角色-权限关联表';
```

### 1.7 业务字段表 (bdc_business_field)

```sql
CREATE TABLE bdc_business_field (
    id                  BIGINT PRIMARY KEY,
    field_code          VARCHAR(50) NOT NULL UNIQUE,
    field_name          VARCHAR(100) NOT NULL,
    field_type          VARCHAR(20) NOT NULL,
    field_category      VARCHAR(50),
    description         TEXT,
    validation_rule     VARCHAR(500),
    example_value       VARCHAR(200),
    is_enum             BOOLEAN DEFAULT FALSE,
    enum_values         JSON,
    enum_description    TEXT,
    is_public           BOOLEAN DEFAULT TRUE,
    division_id         BIGINT REFERENCES bdc_division(id),
    is_active           BOOLEAN DEFAULT TRUE,
    sort_order          INTEGER DEFAULT 0,
    created_by          BIGINT REFERENCES bdc_user(id),
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_business_field_division ON bdc_business_field(division_id);
CREATE INDEX idx_bdc_business_field_type ON bdc_business_field(field_type);
CREATE INDEX idx_bdc_business_field_enum ON bdc_business_field(is_enum);

COMMENT ON TABLE bdc_business_field IS '业务字段定义表（支持枚举类型）';
COMMENT ON COLUMN bdc_business_field.field_type IS '字段类型：text/number/date/enum/boolean';
COMMENT ON COLUMN bdc_business_field.is_public IS 'true=全局共享，false=区县私有';
COMMENT ON COLUMN bdc_business_field.enum_values IS '枚举值列表 JSON 数组';
```

### 1.8 档案类型表 (bdc_archive_type)

```sql
CREATE TABLE bdc_archive_type (
    id                  BIGINT PRIMARY KEY,
    type_code           VARCHAR(50) NOT NULL UNIQUE,
    type_name           VARCHAR(100) NOT NULL,
    category            VARCHAR(50),
    parent_code         VARCHAR(50),
    match_keywords      JSON,
    match_logic         VARCHAR(20) DEFAULT 'any',
    priority            INTEGER DEFAULT 0,
    sort_order          INTEGER DEFAULT 0,
    is_public           BOOLEAN DEFAULT TRUE,
    division_id         BIGINT REFERENCES bdc_division(id),
    is_active           BOOLEAN DEFAULT TRUE,
    created_by          BIGINT REFERENCES bdc_user(id),
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_archive_type_code ON bdc_archive_type(type_code);
CREATE INDEX idx_bdc_archive_type_division ON bdc_archive_type(division_id);

COMMENT ON TABLE bdc_archive_type IS '档案类型表（支持关键字匹配）';
COMMENT ON COLUMN bdc_archive_type.match_keywords IS '匹配关键字 JSON 数组，如 ["合同", "契约", "补充协议"]';
COMMENT ON COLUMN bdc_archive_type.match_logic IS '匹配逻辑：any=匹配任意，all=匹配全部';
COMMENT ON COLUMN bdc_archive_type.priority IS '档案类型优先级（数字越小优先级越高）';
```

### 1.9 数据源配置表 (bdc_data_source)

```sql
CREATE TABLE bdc_data_source (
    id                  BIGINT PRIMARY KEY,
    name                VARCHAR(100) NOT NULL,
    division_id         BIGINT REFERENCES bdc_division(id),
    is_public           BOOLEAN DEFAULT FALSE,
    db_type             VARCHAR(20) NOT NULL,
    host                VARCHAR(255) NOT NULL,
    port                INTEGER NOT NULL,
    database_name       VARCHAR(100) NOT NULL,
    username            VARCHAR(100) NOT NULL,
    password_enc        VARCHAR(500) NOT NULL,
    connection_url      VARCHAR(500),
    schema_name         VARCHAR(100),
    is_active           BOOLEAN DEFAULT TRUE,
    last_test_at        TIMESTAMP WITH TIME ZONE,
    last_test_status    VARCHAR(20),
    created_by          BIGINT REFERENCES bdc_user(id),
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_data_source_division ON bdc_data_source(division_id);
CREATE INDEX idx_bdc_data_source_public ON bdc_data_source(is_public);

COMMENT ON TABLE bdc_data_source IS '数据源配置表';
COMMENT ON COLUMN bdc_data_source.db_type IS '数据库类型：oracle/sql_server/postgresql/mysql';
COMMENT ON COLUMN bdc_data_source.password_enc IS '加密后的密码';
```

### 1.10 数据源 SQL 模板表 (bdc_data_source_sql)

```sql
CREATE TABLE bdc_data_source_sql (
    id                  BIGINT PRIMARY KEY,
    data_source_id      BIGINT NOT NULL REFERENCES bdc_data_source(id) ON DELETE CASCADE,
    source_type         VARCHAR(20) NOT NULL,
    archive_type        VARCHAR(50) NOT NULL,
    sql_template        TEXT NOT NULL,
    params_schema       JSON,
    result_schema       JSON,
    description         TEXT,
    is_active           BOOLEAN DEFAULT TRUE,
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_data_source_sql_source ON bdc_data_source_sql(data_source_id);
CREATE INDEX idx_bdc_data_source_sql_type ON bdc_data_source_sql(source_type, archive_type);

COMMENT ON TABLE bdc_data_source_sql IS '数据源 SQL 模板表';
COMMENT ON COLUMN bdc_data_source_sql.source_type IS '数据来源类型：1100-登记系统，2020-区县档案，1910-治理库';
COMMENT ON COLUMN bdc_data_source_sql.sql_template IS '可配置 SQL 模板';
```

### 1.11 提示词模板表 (bdc_prompt_template)

```sql
CREATE TABLE bdc_prompt_template (
    id                  BIGINT PRIMARY KEY,
    template_name       VARCHAR(100) NOT NULL,
    template_type       VARCHAR(20) NOT NULL,
    content             TEXT NOT NULL,
    archive_type        VARCHAR(50),
    is_public           BOOLEAN DEFAULT TRUE,
    division_id         BIGINT REFERENCES bdc_division(id),
    is_active           BOOLEAN DEFAULT TRUE,
    created_by          BIGINT REFERENCES bdc_user(id),
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_prompt_template_type ON bdc_prompt_template(template_type);
CREATE INDEX idx_bdc_prompt_template_archive ON bdc_prompt_template(archive_type);

COMMENT ON TABLE bdc_prompt_template IS '提示词模板表';
COMMENT ON COLUMN bdc_prompt_template.template_type IS '模板类型：system-系统提示词，user-用户提示词';
COMMENT ON COLUMN bdc_prompt_template.archive_type IS '关联档案类型（可选）';
```

### 1.12 OCR 模型配置表 (bdc_ocr_model)

```sql
CREATE TABLE bdc_ocr_model (
    id                  BIGINT PRIMARY KEY,
    model_name          VARCHAR(100) NOT NULL,
    provider            VARCHAR(20) NOT NULL,
    endpoint_url        VARCHAR(500),
    request_headers     JSON,
    auth_type           VARCHAR(20),
    auth_config         JSON,
    timeout_seconds     INTEGER DEFAULT 30,
    is_active           BOOLEAN DEFAULT TRUE,
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_ocr_model_provider ON bdc_ocr_model(provider);

COMMENT ON TABLE bdc_ocr_model IS 'OCR 模型配置表';
COMMENT ON COLUMN bdc_ocr_model.provider IS '提供方：internal/glm-ocr/paddleocr/aliyun/ceyuan/custom';
```

### 1.13 接口配置表 (bdc_interface_config)

```sql
CREATE TABLE bdc_interface_config (
    id                  BIGINT PRIMARY KEY,
    interface_code      VARCHAR(50) NOT NULL UNIQUE,
    interface_name      VARCHAR(100) NOT NULL,
    interface_type      VARCHAR(20) NOT NULL,
    endpoint_url        VARCHAR(500) NOT NULL,
    request_method      VARCHAR(10) DEFAULT 'POST',
    request_headers     JSON,
    auth_type           VARCHAR(20),
    auth_config         JSON,
    timeout_seconds     INTEGER DEFAULT 30,
    retry_count         INTEGER DEFAULT 3,
    is_active           BOOLEAN DEFAULT TRUE,
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_interface_config_code ON bdc_interface_config(interface_code);
CREATE INDEX idx_bdc_interface_config_type ON bdc_interface_config(interface_type);

COMMENT ON TABLE bdc_interface_config IS '接口配置表';
COMMENT ON COLUMN bdc_interface_config.interface_type IS '接口类型：ocr/archive/storage';
```

### 1.14 系统参数表 (bdc_system_param)

```sql
CREATE TABLE bdc_system_param (
    id                  BIGINT PRIMARY KEY,
    param_key           VARCHAR(100) NOT NULL UNIQUE,
    param_value         TEXT NOT NULL,
    param_type          VARCHAR(20) DEFAULT 'STRING',
    description         TEXT,
    division_id         BIGINT REFERENCES bdc_division(id),
    is_public           BOOLEAN DEFAULT TRUE,
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_system_param_key ON bdc_system_param(param_key);

COMMENT ON TABLE bdc_system_param IS '系统参数表';
COMMENT ON COLUMN bdc_system_param.param_type IS '参数类型：STRING/NUMBER/BOOLEAN/JSON';
```

### 1.15 操作日志表 (bdc_audit_log)

```sql
CREATE TABLE bdc_audit_log (
    id                  BIGINT PRIMARY KEY,
    user_id             BIGINT REFERENCES bdc_user(id),
    division_id         BIGINT REFERENCES bdc_division(id),
    operation           VARCHAR(50) NOT NULL,
    resource_type       VARCHAR(50) NOT NULL,
    resource_id         BIGINT,
    request_url         VARCHAR(500),
    request_method      VARCHAR(10),
    request_params      JSON,
    response_status     INTEGER,
    error_message       TEXT,
    ip_address          VARCHAR(45),
    user_agent          VARCHAR(500),
    duration_ms         INTEGER,
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_audit_log_user ON bdc_audit_log(user_id);
CREATE INDEX idx_bdc_audit_log_division ON bdc_audit_log(division_id);
CREATE INDEX idx_bdc_audit_log_operation ON bdc_audit_log(operation);
CREATE INDEX idx_bdc_audit_log_resource ON bdc_audit_log(resource_type, resource_id);
CREATE INDEX idx_bdc_audit_log_created ON bdc_audit_log(created_at);

COMMENT ON TABLE bdc_audit_log IS '操作日志表';
```

---

## 二、档案文件模块（archive-api）

### 2.1 档案批次表 (bdc_archive_batch)

```sql
CREATE TABLE bdc_archive_batch (
    id                  BIGINT PRIMARY KEY,
    batch_no            VARCHAR(50) NOT NULL UNIQUE,
    batch_name          VARCHAR(200) NOT NULL,
    division_id         BIGINT NOT NULL REFERENCES bdc_division(id),
    data_source_id      BIGINT REFERENCES bdc_data_source(id),
    data_source_sql_id  BIGINT REFERENCES bdc_data_source_sql(id),
    source_type         VARCHAR(20) NOT NULL,
    archive_type        VARCHAR(50),
    query_conditions    JSON,
    total_count         INTEGER DEFAULT 0,
    status              VARCHAR(20) DEFAULT 'PENDING',
    created_by          BIGINT REFERENCES bdc_user(id),
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_archive_batch_division ON bdc_archive_batch(division_id);
CREATE INDEX idx_bdc_archive_batch_status ON bdc_archive_batch(status);
CREATE INDEX idx_bdc_archive_batch_source_sql ON bdc_archive_batch(data_source_sql_id);

COMMENT ON TABLE bdc_archive_batch IS '档案批次表（基于 SQL 查询的档案批次）';
COMMENT ON COLUMN bdc_archive_batch.batch_name IS '批次名称，命名规则：区县简称_档案类型_数据源类型_创建日期_序号';
COMMENT ON COLUMN bdc_archive_batch.source_type IS '数据来源：1100-登记系统，2020-区县档案，1910-治理库';
```

### 2.2 档案表 (bdc_archive)

```sql
CREATE TABLE bdc_archive (
    id                  BIGINT PRIMARY KEY,
    business_id         VARCHAR(100) NOT NULL,
    business_type       VARCHAR(50) NOT NULL,
    division_id         BIGINT NOT NULL REFERENCES bdc_division(id),
    archive_type        VARCHAR(50) NOT NULL,
    batch_id            BIGINT REFERENCES bdc_archive_batch(id),
    archive_code        VARCHAR(100),
    archive_title       VARCHAR(200),
    datasource          VARCHAR(20) NOT NULL,
    page_count          INTEGER DEFAULT 0,
    has_file            BOOLEAN DEFAULT FALSE,
    file_status         VARCHAR(20) DEFAULT 'PENDING',
    preprocess_fail_reason TEXT,
    source_data         JSON,
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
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
COMMENT ON COLUMN bdc_archive.file_status IS '文件状态：PENDING/PROCESSING/COMPLETED/FAILED';
```

### 2.3 档案文件表 (bdc_archive_file)

```sql
CREATE TABLE bdc_archive_file (
    id                  BIGINT PRIMARY KEY,
    archive_id          BIGINT NOT NULL REFERENCES bdc_archive(id) ON DELETE CASCADE,
    file_uuid           VARCHAR(100) NOT NULL UNIQUE,
    file_name           VARCHAR(255) NOT NULL,
    file_path           VARCHAR(500),
    file_size           BIGINT,
    file_type           VARCHAR(50),
    page_number         INTEGER DEFAULT 1,
    width               INTEGER,
    height              INTEGER,
    dpi                 INTEGER,
    is_preprocessed     BOOLEAN DEFAULT FALSE,
    preprocess_params   JSON,
    storage_location    VARCHAR(50),
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_archive_file_archive ON bdc_archive_file(archive_id);
CREATE INDEX idx_bdc_archive_file_uuid ON bdc_archive_file(file_uuid);

COMMENT ON TABLE bdc_archive_file IS '档案文件表（一页一个记录）';
COMMENT ON COLUMN bdc_archive_file.file_uuid IS '文件 UUID，用于对象存储';
COMMENT ON COLUMN bdc_archive_file.preprocess_params IS '预处理参数 JSON';
```

### 2.4 业务来源表 (bdc_business_source)

```sql
CREATE TABLE bdc_business_source (
    id                  BIGINT PRIMARY KEY,
    batch_id            BIGINT NOT NULL REFERENCES bdc_archive_batch(id),
    business_id         VARCHAR(100) NOT NULL,
    business_type       VARCHAR(50) NOT NULL,
    datasource          VARCHAR(20) NOT NULL,
    dyid                VARCHAR(100),
    maintype_id         VARCHAR(50),
    maintype_name       VARCHAR(100),
    subtype_id          VARCHAR(50),
    subtype_name        VARCHAR(100),
    is_archive_gen      BOOLEAN DEFAULT FALSE,
    division_id         BIGINT NOT NULL REFERENCES bdc_division(id),
    source_data         JSON,
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE (batch_id, business_id, datasource)
);

CREATE INDEX idx_bdc_business_source_batch ON bdc_business_source(batch_id);
CREATE INDEX idx_bdc_business_source_business ON bdc_business_source(business_id);
CREATE INDEX idx_bdc_business_source_division ON bdc_business_source(division_id);
CREATE INDEX idx_bdc_business_source_datasource ON bdc_business_source(datasource);

COMMENT ON TABLE bdc_business_source IS '业务来源表（档案所属业务对象维度信息）';
COMMENT ON COLUMN bdc_business_source.dyid IS '登记系统 DYID';
COMMENT ON COLUMN bdc_business_source.datasource IS '数据来源：1100/2020/1910';
```

---

## 三、OCR 模板模块（ocr-api）

### 3.1 OCR 模板表 (bdc_ocr_template)

```sql
CREATE TABLE bdc_ocr_template (
    id                  BIGINT PRIMARY KEY,
    template_name       VARCHAR(100) NOT NULL,
    division_id         BIGINT NOT NULL REFERENCES bdc_division(id),
    archive_type        VARCHAR(50) NOT NULL,
    archive_id          BIGINT REFERENCES bdc_archive(id),
    is_public           BOOLEAN DEFAULT FALSE,
    status              VARCHAR(20) DEFAULT 'DRAFT',
    reference_file_uuid VARCHAR(100),
    ocr_model_id        BIGINT REFERENCES bdc_ocr_model(id),
    system_prompt       TEXT,
    user_prompt         TEXT,
    output_schema       JSON NOT NULL,
    current_version     INTEGER DEFAULT 1,
    parent_id           BIGINT REFERENCES bdc_ocr_template(id),
    created_by          BIGINT REFERENCES bdc_user(id),
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_ocr_template_division ON bdc_ocr_template(division_id);
CREATE INDEX idx_bdc_ocr_template_archive_type ON bdc_ocr_template(archive_type);
CREATE INDEX idx_bdc_ocr_template_status ON bdc_ocr_template(status);
CREATE INDEX idx_bdc_ocr_template_archive ON bdc_ocr_template(archive_id);

COMMENT ON TABLE bdc_ocr_template IS 'OCR 模板表';
COMMENT ON COLUMN bdc_ocr_template.status IS '状态：draft-草稿，official-正式';
COMMENT ON COLUMN bdc_ocr_template.archive_id IS '关联档案 ID，用于模板验证界面';
COMMENT ON COLUMN bdc_ocr_template.output_schema IS '完整的 JSON Schema 定义';
```

### 3.2 模板版本表 (bdc_template_version)

```sql
CREATE TABLE bdc_template_version (
    id                  BIGINT PRIMARY KEY,
    template_id         BIGINT NOT NULL REFERENCES bdc_ocr_template(id) ON DELETE CASCADE,
    version_number      VARCHAR(20) NOT NULL,
    version             INTEGER NOT NULL,
    change_type         VARCHAR(20),
    change_summary      TEXT,
    change_reason       TEXT,
    snapshot_data       JSON NOT NULL,
    created_by          BIGINT REFERENCES bdc_user(id),
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    is_active           BOOLEAN DEFAULT FALSE
);

CREATE INDEX idx_bdc_template_version_template ON bdc_template_version(template_id);
CREATE UNIQUE INDEX idx_bdc_template_version_unique ON bdc_template_version(template_id, version);
CREATE INDEX idx_bdc_template_version_active ON bdc_template_version(is_active);

COMMENT ON TABLE bdc_template_version IS 'OCR 模板版本表';
COMMENT ON COLUMN bdc_template_version.change_type IS '变更类型：major-字段增删，minor-配置调整，patch-修复性修改';
COMMENT ON COLUMN bdc_template_version.snapshot_data IS '模板完整快照';
COMMENT ON COLUMN bdc_template_version.is_active IS '是否当前生效版本';
```

### 3.3 模板字段配置表 (bdc_template_field)

```sql
CREATE TABLE bdc_template_field (
    id                  BIGINT PRIMARY KEY,
    version_id          BIGINT NOT NULL REFERENCES bdc_template_version(id) ON DELETE CASCADE,
    business_field_id   BIGINT NOT NULL REFERENCES bdc_business_field(id),
    field_priority      INTEGER DEFAULT 0,
    archive_type_priority INTEGER DEFAULT 0,
    is_required         BOOLEAN DEFAULT FALSE,
    sort_order          INTEGER DEFAULT 0,
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE (version_id, business_field_id)
);

CREATE INDEX idx_bdc_template_field_version ON bdc_template_field(version_id);
CREATE INDEX idx_bdc_template_field_business ON bdc_template_field(business_field_id);

COMMENT ON TABLE bdc_template_field IS '模板字段配置表';
COMMENT ON COLUMN bdc_template_field.field_priority IS '关键字优先级（字段内）';
COMMENT ON COLUMN bdc_template_field.archive_type_priority IS '档案类型优先级（字段间）';
```

### 3.4 OCR 返回字段配置表 (bdc_ocr_return_field)

```sql
CREATE TABLE bdc_ocr_return_field (
    id                  BIGINT PRIMARY KEY,
    template_field_id   BIGINT NOT NULL REFERENCES bdc_template_field(id) ON DELETE CASCADE,
    field_label         VARCHAR(100) NOT NULL,
    field_name          VARCHAR(100) NOT NULL,
    json_key            VARCHAR(100) NOT NULL,
    priority            INTEGER NOT NULL,
    description         TEXT,
    sort_order          INTEGER DEFAULT 0,
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_ocr_return_field_template_field ON bdc_ocr_return_field(template_field_id);
CREATE INDEX idx_bdc_ocr_return_field_priority ON bdc_ocr_return_field(priority);

COMMENT ON TABLE bdc_ocr_return_field IS 'OCR 返回字段配置表（支持可编辑和新增）';
COMMENT ON COLUMN bdc_ocr_return_field.field_label IS '字段显示名（中文）';
COMMENT ON COLUMN bdc_ocr_return_field.json_key IS 'JSON 中的 key';
COMMENT ON COLUMN bdc_ocr_return_field.priority IS '优先级（数字越小优先级越高）';
```

### 3.5 模板验证记录表 (bdc_template_validation)

```sql
CREATE TABLE bdc_template_validation (
    id                      BIGINT PRIMARY KEY,
    template_id             BIGINT REFERENCES bdc_ocr_template(id),
    archive_id              BIGINT NOT NULL REFERENCES bdc_archive(id),
    division_id             BIGINT NOT NULL REFERENCES bdc_division(id),
    status                  VARCHAR(20) DEFAULT 'PENDING',
    ocr_result_json         JSON,
    mapped_result_json      JSON,
    satisfaction_rating     VARCHAR(20),
    satisfaction_feedback   TEXT,
    validated_by            BIGINT REFERENCES bdc_user(id),
    validated_at            TIMESTAMP WITH TIME ZONE,
    created_by              BIGINT REFERENCES bdc_user(id),
    created_at              TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at              TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_template_validation_template ON bdc_template_validation(template_id);
CREATE INDEX idx_bdc_template_validation_archive ON bdc_template_validation(archive_id);
CREATE INDEX idx_bdc_template_validation_status ON bdc_template_validation(status);

COMMENT ON TABLE bdc_template_validation IS '模板验证记录表';
COMMENT ON COLUMN bdc_template_validation.status IS '状态：PENDING/PROCESSING/SUCCESS/FAILED';
COMMENT ON COLUMN bdc_template_validation.satisfaction_rating IS '满意度：satisfied/neutral/unsatisfied';
COMMENT ON COLUMN bdc_template_validation.ocr_result_json IS 'OCR 原始结果';
COMMENT ON COLUMN bdc_template_validation.mapped_result_json IS '映射后的业务字段结果';
```

---

## 四、OCR 任务模块（ocr-api）

### 4.1 OCR 任务表 (bdc_ocr_task)

```sql
CREATE TABLE bdc_ocr_task (
    id                  BIGINT PRIMARY KEY,
    task_no             VARCHAR(50) NOT NULL UNIQUE,
    division_id         BIGINT NOT NULL REFERENCES bdc_division(id),
    task_type           VARCHAR(20) NOT NULL,
    task_mode           VARCHAR(20) NOT NULL,
    business_id         VARCHAR(100),
    batch_id            BIGINT REFERENCES bdc_archive_batch(id),
    archive_type        VARCHAR(50),
    template_id         BIGINT REFERENCES bdc_ocr_template(id),
    template_version_id BIGINT REFERENCES bdc_template_version(id),
    total_count         INTEGER DEFAULT 0,
    completed_count     INTEGER DEFAULT 0,
    success_count       INTEGER DEFAULT 0,
    failed_count        INTEGER DEFAULT 0,
    cancelled_count     INTEGER DEFAULT 0,
    status              VARCHAR(20) DEFAULT 'PENDING',
    progress            NUMERIC(5,2) DEFAULT 0,
    priority            INTEGER DEFAULT 0,
    speed_limit         INTEGER,
    scheduled_at        TIMESTAMP WITH TIME ZONE,
    started_at          TIMESTAMP WITH TIME ZONE,
    completed_at        TIMESTAMP WITH TIME ZONE,
    created_by          BIGINT REFERENCES bdc_user(id),
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_ocr_task_division ON bdc_ocr_task(division_id);
CREATE INDEX idx_bdc_ocr_task_status ON bdc_ocr_task(status);
CREATE INDEX idx_bdc_ocr_task_batch ON bdc_ocr_task(batch_id);
CREATE INDEX idx_bdc_ocr_task_template_version ON bdc_ocr_task(template_version_id);

COMMENT ON TABLE bdc_ocr_task IS 'OCR 任务表';
COMMENT ON COLUMN bdc_ocr_task.task_type IS '任务类型：SINGLE-单个业务，BATCH-批量业务';
COMMENT ON COLUMN bdc_ocr_task.task_mode IS '任务模式：MANUAL-手动创建，AUTO-自动创建';
COMMENT ON COLUMN bdc_ocr_task.status IS '状态：PENDING/PROCESSING/PAUSED/COMPLETED/FAILED/CANCELLED/VOIDED';
```

### 4.2 OCR 子任务表 (bdc_ocr_subtask)

```sql
CREATE TABLE bdc_ocr_subtask (
    id                  BIGINT PRIMARY KEY,
    task_id             BIGINT NOT NULL REFERENCES bdc_ocr_task(id) ON DELETE CASCADE,
    subtask_no          VARCHAR(50) NOT NULL UNIQUE,
    business_id         VARCHAR(100) NOT NULL,
    archive_id          BIGINT REFERENCES bdc_archive(id),
    archive_type        VARCHAR(50) NOT NULL,
    template_version_id BIGINT REFERENCES bdc_template_version(id),
    file_uuids          TEXT,
    page_count          INTEGER DEFAULT 0,
    status              VARCHAR(20) DEFAULT 'PENDING',
    retry_count         INTEGER DEFAULT 0,
    max_retry           INTEGER DEFAULT 3,
    error_message       TEXT,
    queue_name          VARCHAR(100),
    queued_at           TIMESTAMP WITH TIME ZONE,
    started_at          TIMESTAMP WITH TIME ZONE,
    completed_at        TIMESTAMP WITH TIME ZONE,
    processing_time     INTEGER,
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_ocr_subtask_task ON bdc_ocr_subtask(task_id);
CREATE INDEX idx_bdc_ocr_subtask_business ON bdc_ocr_subtask(business_id);
CREATE INDEX idx_bdc_ocr_subtask_status ON bdc_ocr_subtask(status);
CREATE INDEX idx_bdc_ocr_subtask_queue ON bdc_ocr_subtask(queue_name);

COMMENT ON TABLE bdc_ocr_subtask IS 'OCR 子任务表';
COMMENT ON COLUMN bdc_ocr_subtask.status IS '状态：PENDING/PROCESSING/COMPLETED/FAILED';
COMMENT ON COLUMN bdc_ocr_subtask.file_uuids IS '处理的文件 UUID 列表（逗号分隔）';
```

### 4.3 OCR 历史任务表 (bdc_ocr_task_his)

```sql
CREATE TABLE bdc_ocr_task_his (
    id                  BIGINT PRIMARY KEY,
    original_task_id    BIGINT NOT NULL,
    task_no             VARCHAR(50) NOT NULL,
    division_id         BIGINT NOT NULL,
    task_type           VARCHAR(20) NOT NULL,
    task_mode           VARCHAR(20) NOT NULL,
    business_id         VARCHAR(100),
    batch_id            BIGINT,
    archive_type        VARCHAR(50),
    template_id         BIGINT,
    template_version_id BIGINT,
    total_count         INTEGER DEFAULT 0,
    completed_count     INTEGER DEFAULT 0,
    success_count       INTEGER DEFAULT 0,
    failed_count        INTEGER DEFAULT 0,
    cancelled_count     INTEGER DEFAULT 0,
    status              VARCHAR(20),
    progress            NUMERIC(5,2) DEFAULT 0,
    started_at          TIMESTAMP WITH TIME ZONE,
    completed_at        TIMESTAMP WITH TIME ZONE,
    created_by          BIGINT,
    created_at          TIMESTAMP WITH TIME ZONE,
    archived_at         TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_ocr_task_his_division ON bdc_ocr_task_his(division_id);
CREATE INDEX idx_bdc_ocr_task_his_archived ON bdc_ocr_task_his(archived_at);

COMMENT ON TABLE bdc_ocr_task_his IS 'OCR 历史任务表（归档数据）';
COMMENT ON COLUMN bdc_ocr_task_his.original_task_id IS '原任务 ID';
COMMENT ON COLUMN bdc_ocr_task_his.archived_at IS '归档时间';
```

### 4.4 OCR 历史子任务表 (bdc_ocr_subtask_his)

```sql
CREATE TABLE bdc_ocr_subtask_his (
    id                  BIGINT PRIMARY KEY,
    original_subtask_id BIGINT NOT NULL,
    task_id             BIGINT NOT NULL,
    subtask_no          VARCHAR(50) NOT NULL,
    business_id         VARCHAR(100) NOT NULL,
    archive_id          BIGINT,
    archive_type        VARCHAR(50) NOT NULL,
    template_version_id BIGINT,
    file_uuids          TEXT,
    page_count          INTEGER DEFAULT 0,
    status              VARCHAR(20),
    retry_count         INTEGER DEFAULT 0,
    error_message       TEXT,
    started_at          TIMESTAMP WITH TIME ZONE,
    completed_at        TIMESTAMP WITH TIME ZONE,
    processing_time     INTEGER,
    created_at          TIMESTAMP WITH TIME ZONE,
    archived_at         TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_ocr_subtask_his_task ON bdc_ocr_subtask_his(task_id);
CREATE INDEX idx_bdc_ocr_subtask_his_archived ON bdc_ocr_subtask_his(archived_at);

COMMENT ON TABLE bdc_ocr_subtask_his IS 'OCR 历史子任务表（归档数据）';
```

---

## 五、OCR 结果模块（ocr-api）

### 5.1 OCR 结果表 (bdc_ocr_result)

存储 OCR 识别的原始 JSON 结果，包含档案信息。

```sql
CREATE TABLE bdc_ocr_result (
    id                    BIGSERIAL PRIMARY KEY,
    subtask_id            BIGINT NOT NULL REFERENCES bdc_ocr_subtask(id),

    -- 档案信息
    business_id           VARCHAR(100) NOT NULL,
    business_type         VARCHAR(50),
    division_id           BIGINT NOT NULL,
    archive_id            BIGINT,
    archive_type          VARCHAR(50),
    archive_code          VARCHAR(100),
    archive_file_uuids    JSONB,
    ocr_template_id       BIGINT,

    -- OCR 原始结果
    ocr_result_json       JSONB NOT NULL,

    -- 解析状态
    parse_status          VARCHAR(20) DEFAULT 'pending',
    parse_error           TEXT,

    -- 整体审核状态
    audit_status          VARCHAR(20) DEFAULT 'pending',
    audit_type            VARCHAR(20) DEFAULT 'auto',
    audit_rule            VARCHAR(100),
    audited_by            INTEGER,
    audited_at            TIMESTAMP WITH TIME ZONE,
    audit_comment         TEXT,

    -- 同步状态
    is_synced             BOOLEAN DEFAULT FALSE,
    synced_at             TIMESTAMP WITH TIME ZONE,
    sync_fail_reason      TEXT,

    created_at            TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_ocr_result_subtask ON bdc_ocr_result(subtask_id);
CREATE INDEX idx_ocr_result_business ON bdc_ocr_result(business_id);
CREATE INDEX idx_ocr_result_archive ON bdc_ocr_result(archive_id);
CREATE INDEX idx_ocr_result_parse ON bdc_ocr_result(parse_status);
CREATE INDEX idx_ocr_result_audit ON bdc_ocr_result(audit_status);
```

COMMENT ON TABLE bdc_ocr_result IS 'OCR 识别原始结果表';
COMMENT ON COLUMN bdc_ocr_result.ocr_result_json IS 'OCR 识别的原始 JSON 结果';
COMMENT ON COLUMN bdc_ocr_result.parse_status IS '解析状态：pending/processing/completed/failed';
COMMENT ON COLUMN bdc_ocr_result.audit_status IS '审核状态：pending/auto_approved/approved/rejected';
COMMENT ON COLUMN bdc_ocr_result.audit_type IS '审核类型：auto/manual';

### 5.2 OCR 结果字段表 (bdc_ocr_result_fields)

存储从 OCR 结果解析出的结构化字段，支持 SCALAR/OBJECT/TABLE 三种类型。

```sql
CREATE TABLE bdc_ocr_result_fields (
    id                    BIGSERIAL PRIMARY KEY,
    ocr_result_id         BIGINT NOT NULL REFERENCES bdc_ocr_result(id) ON DELETE CASCADE,

    -- 字段标识
    field_key             VARCHAR(100) NOT NULL,
    field_category        VARCHAR(20) NOT NULL DEFAULT 'SCALAR',
    -- SCALAR: 标量（登记时间、房屋面积）
    -- OBJECT: 对象（转出方、转入方）
    -- TABLE: 表格（交易明细、抵押物清单）

    -- 字段值
    field_value           TEXT,
    field_confidence      FLOAT,
    field_bbox            JSONB,
    field_page            INTEGER,

    -- 层级定位（OBJECT/TABLE 类型）
    parent_key            VARCHAR(100),
    line_index            INTEGER DEFAULT 0,

    -- 字段级审核状态
    audit_status          VARCHAR(20) DEFAULT 'pending',
    audit_decision         VARCHAR(20),
    field_corrected_value  TEXT,
    audited_by            INTEGER,
    audited_at            TIMESTAMP WITH TIME ZONE,
    audit_comment         TEXT,

    -- 来源
    source_field_id       VARCHAR(100),

    created_at            TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_result_fields_result ON bdc_ocr_result_fields(ocr_result_id);
CREATE INDEX idx_result_fields_key ON bdc_ocr_result_fields(field_key);
CREATE INDEX idx_result_fields_parent ON bdc_ocr_result_fields(parent_key, line_index);
```

COMMENT ON TABLE bdc_ocr_result_fields IS 'OCR 结果字段表（解析后的结构化字段）';
COMMENT ON COLUMN bdc_ocr_result_fields.field_category IS '字段类别：SCALAR/OBJECT/TABLE';
COMMENT ON COLUMN bdc_ocr_result_fields.parent_key IS '父级键名（如转出方、交易明细）';
COMMENT ON COLUMN bdc_ocr_result_fields.line_index IS '行索引（TABLE 类型多行时使用）';

### 5.3 OCR 结果合并表 (bdc_ocr_result_union)

存储经过优先级合并后的最终业务字段结果。

```sql
CREATE TABLE bdc_ocr_result_union (
    id                    BIGSERIAL PRIMARY KEY,
    ocr_result_id         BIGINT NOT NULL REFERENCES bdc_ocr_result(id) ON DELETE CASCADE,

    -- 档案信息（冗余存储，便于查询）
    business_id           VARCHAR(100) NOT NULL,
    business_type         VARCHAR(50),
    division_id           BIGINT NOT NULL,
    archive_id            BIGINT,
    archive_type          VARCHAR(50),
    ocr_template_id       BIGINT,

    -- 业务字段标识
    business_field_id      VARCHAR(100) NOT NULL,
    business_field_name   VARCHAR(100) NOT NULL,

    -- 最终值
    field_value           TEXT,
    field_confidence      FLOAT,
    source_field_key      VARCHAR(100),
    source_values         JSONB,

    -- 审核状态
    audit_status          VARCHAR(20) DEFAULT 'pending',
    audited_by            INTEGER,
    audited_at            TIMESTAMP WITH TIME ZONE,
    field_corrected_value  TEXT,
    audit_comment         TEXT,

    created_at            TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_result_union_result ON bdc_ocr_result_union(ocr_result_id);
CREATE INDEX idx_result_union_business ON bdc_ocr_result_union(business_id);
CREATE INDEX idx_result_union_field ON bdc_ocr_result_union(business_field_id);
CREATE INDEX idx_result_union_division ON bdc_ocr_result_union(division_id);
```

COMMENT ON TABLE bdc_ocr_result_union IS 'OCR 结果合并表（优先级合并后的最终业务字段）';
COMMENT ON COLUMN bdc_ocr_result_union.source_values IS '所有候选值 [{"field":"审核日期","value":"2024-01-15","confidence":0.92}]';

### 5.4 模板字段映射表 (bdc_template_field_mapping)

配置业务字段到 OCR 提取字段的映射关系和优先级。

```sql
CREATE TABLE bdc_template_field_mapping (
    id                    BIGSERIAL PRIMARY KEY,
    template_field_id     BIGINT NOT NULL REFERENCES bdc_template_field(id),

    -- 映射的 OCR 字段
    source_field_key      VARCHAR(100) NOT NULL,
    priority              INTEGER NOT NULL DEFAULT 1,

    -- 映射类型
    mapping_type          VARCHAR(20) NOT NULL DEFAULT 'direct',
    -- direct: 直接映射
    -- transform: 转换映射（如日期格式转换）
    -- conditional: 条件映射

    transform_rule        JSONB,

    created_at            TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_field_mapping_template ON bdc_template_field_mapping(template_field_id);
CREATE INDEX idx_field_mapping_priority ON bdc_template_field_mapping(template_field_id, priority);
```

COMMENT ON TABLE bdc_template_field_mapping IS '模板字段映射表（业务字段到 OCR 字段的映射和优先级）';
COMMENT ON COLUMN bdc_template_field_mapping.priority IS '优先级（数字越小优先级越高）';

### 5.5 字段冲突记录表 (bdc_field_conflict)

```sql
CREATE TABLE bdc_field_conflict (
    id                  BIGINT PRIMARY KEY,
    business_id         VARCHAR(100) NOT NULL,
    division_id         BIGINT NOT NULL REFERENCES bdc_division(id),
    field_name          VARCHAR(100) NOT NULL,
    conflict_values     JSON NOT NULL,
    selected_value      TEXT NOT NULL,
    selected_source     VARCHAR(100),
    select_reason       VARCHAR(50),
    manual_override     BOOLEAN DEFAULT FALSE,
    override_user_id    BIGINT REFERENCES bdc_user(id),
    audit_log           JSON,
    created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_bdc_field_conflict_business ON bdc_field_conflict(business_id);
CREATE INDEX idx_bdc_field_conflict_field ON bdc_field_conflict(field_name);

COMMENT ON TABLE bdc_field_conflict IS '字段冲突记录表';
COMMENT ON COLUMN bdc_field_conflict.conflict_values IS '冲突值列表 [{source, value, confidence}]';
COMMENT ON COLUMN bdc_field_conflict.select_reason IS '选择原因：priority/confidence/manual';
COMMENT ON COLUMN bdc_field_conflict.manual_override IS '是否人工覆盖';

---

## 六、数据同步设计

### 6.1 同步策略

- **实时同步**: OCR 结果审核通过后，触发同步
- **批量同步**: 定时任务批量同步未同步数据
- **失败重试**: 同步失败记录原因，支持手动重试
- **同步范围**: 仅同步业务相关表，不同步配置表

### 6.2 同步表映射

| PostgreSQL 表 | Oracle 表 | 同步方式 |
|---------------|-----------|----------|
| bdc_ocr_result | BDC_OCR_RESULT | 实时 + 批量 |
| bdc_field_conflict | BDC_FIELD_CONFLICT | 实时 |
| bdc_archive | BDC_ARCHIVE | 按需 |
| bdc_business_source | BDC_BUSINESS_SOURCE | 按需 |

---

## 七、枚举定义（packages/shared）

```python
from enum import Enum

class ArchiveTypeMatchLogic(str, Enum):
    """档案类型匹配逻辑"""
    ANY = "any"
    ALL = "all"

class OCRTemplateStatus(str, Enum):
    """OCR 模板状态"""
    DRAFT = "draft"
    OFFICIAL = "official"

class OCRTaskStatus(str, Enum):
    """OCR 任务状态"""
    PENDING = "pending"
    PROCESSING = "processing"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    VOIDED = "voided"

class OCRSubtaskStatus(str, Enum):
    """OCR 子任务状态"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class ValidationStatus(str, Enum):
    """验证状态"""
    PENDING = "pending"
    PROCESSING = "processing"
    SUCCESS = "success"
    FAILED = "failed"

class SatisfactionRating(str, Enum):
    """满意度评分"""
    SATISFIED = "satisfied"
    NEUTRAL = "neutral"
    UNSATISFIED = "unsatisfied"

class BusinessFieldType(str, Enum):
    """业务字段类型"""
    TEXT = "text"
    NUMBER = "number"
    DATE = "date"
    ENUM = "enum"
    BOOLEAN = "boolean"

class DataSourceType(str, Enum):
    """数据源类型"""
    ORACLE = "oracle"
    SQL_SERVER = "sql_server"
    POSTGRESQL = "postgresql"
    MYSQL = "mysql"

class OCRModelProvider(str, Enum):
    """OCR 模型提供方"""
    INTERNAL = "internal"
    OLLAMA = "ollama"
    CUSTOM = "custom"

class ChangeType(str, Enum):
    """模板变更类型"""
    MAJOR = "major"
    MINOR = "minor"
    PATCH = "patch"

class ConflictSelectReason(str, Enum):
    """冲突选择原因"""
    PRIORITY = "priority"
    CONFIDENCE = "confidence"
    MANUAL = "manual"
```

---

## 附录：实体统计

| 服务 | 实体数量 | 实体列表 |
|------|----------|----------|
| main-api | 15 | division, user, role, user_division, permission, role_permission, business_field, archive_type, data_source, data_source_sql, prompt_template, ocr_model, interface_config, system_param, audit_log |
| archive-api | 4 | archive_batch, archive, archive_file, business_source |
| ocr-api | 11 | ocr_template, template_version, template_field, ocr_return_field, template_validation, ocr_task, ocr_subtask, ocr_task_his, ocr_subtask_his, ocr_result, field_conflict |
| **合计** | **30** | - |

---

**文档版本**: 4.0
**创建时间**: 2026-03-17
**最后更新**: 2026-03-22
