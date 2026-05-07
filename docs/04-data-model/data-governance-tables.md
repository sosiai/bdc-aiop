# 数据治理模块 - 实体字段定义

> **文档信息**
> - 版本: 1.0
> - 创建时间: 2026-03-22
> - 范围: 数据治理 OCR 平台所有实体
> - 对应服务: archive-api, ocr-api, main-api

---

## 目录

1. [main-api 实体](#一main-api-实体平台层)
2. [archive-api 实体](#二archive-api-实体档案服务)
3. [ocr-api 实体](#三ocr-api-实体ocr服务)
4. [索引汇总](#四索引汇总)
5. [字段类型映射](#五字段类型映射)

---

## 一、main-api 实体（平台层）

### 1.1 区县表 (bdc_division)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| division_code | VARCHAR(20) | N | - | UK | 区县编码，如 HD |
| division_name | VARCHAR(100) | N | - | - | 区县名称，如 海淀区 |
| parent_id | BIGINT | Y | - | FK | 父级区县ID |
| level | INTEGER | N | 1 | - | 层级：1-市，2-区，3-街道 |
| is_active | BOOLEAN | Y | TRUE | - | 是否启用 |
| sort_order | INTEGER | Y | 0 | - | 排序号 |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |
| updated_at | TIMESTAMP TZ | Y | NOW() | - | 更新时间 |

**索引**: PRIMARY KEY (id), UNIQUE (division_code)

---

### 1.2 用户表 (bdc_user)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| username | VARCHAR(50) | N | - | UK | 登录账号 |
| password_hash | VARCHAR(255) | N | - | - | 密码哈希 |
| real_name | VARCHAR(50) | N | - | - | 真实姓名 |
| email | VARCHAR(100) | Y | - | - | 邮箱 |
| phone | VARCHAR(20) | Y | - | - | 手机号 |
| avatar_url | VARCHAR(500) | Y | - | - | 头像URL |
| is_active | BOOLEAN | Y | TRUE | - | 是否启用 |
| last_login_at | TIMESTAMP TZ | Y | - | - | 最后登录时间 |
| last_login_ip | VARCHAR(45) | Y | - | - | 最后登录IP |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |
| updated_at | TIMESTAMP TZ | Y | NOW() | - | 更新时间 |

**索引**: PRIMARY KEY (id), UNIQUE (username), INDEX (username)

---

### 1.3 角色表 (bdc_role)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| role_code | VARCHAR(50) | N | - | UK | 角色编码 |
| role_name | VARCHAR(100) | N | - | - | 角色名称 |
| description | TEXT | Y | - | - | 角色描述 |
| is_system | BOOLEAN | Y | FALSE | - | 是否系统内置角色 |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |
| updated_at | TIMESTAMP TZ | Y | NOW() | - | 更新时间 |

**索引**: PRIMARY KEY (id), UNIQUE (role_code), INDEX (role_code)

---

### 1.4 用户-区县关联表 (bdc_user_division)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| user_id | BIGINT | N | - | FK | 用户ID |
| division_id | BIGINT | N | - | FK | 区县ID |
| role_id | BIGINT | Y | - | FK | 在该区县的角色 |
| is_primary | BOOLEAN | Y | FALSE | - | 是否主区县 |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |

**索引**: PRIMARY KEY (id), UNIQUE (user_id, division_id), INDEX (user_id), INDEX (division_id)

---

### 1.5 权限表 (bdc_permission)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| perm_code | VARCHAR(100) | N | - | UK | 权限编码，如 dg:ocr:submit |
| perm_name | VARCHAR(100) | N | - | - | 权限名称 |
| resource_type | VARCHAR(50) | N | - | - | 资源类型，如 ocr、template |
| action | VARCHAR(50) | N | - | - | 操作类型，如 create、read、update、delete |
| description | TEXT | Y | - | - | 权限描述 |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |

**索引**: PRIMARY KEY (id), UNIQUE (perm_code), INDEX (perm_code)

---

### 1.6 角色-权限关联表 (bdc_role_permission)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| role_id | BIGINT | N | - | FK | 角色ID |
| permission_id | BIGINT | N | - | FK | 权限ID |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |

**索引**: PRIMARY KEY (id), UNIQUE (role_id, permission_id), INDEX (role_id)

---

### 1.7 业务字段表 (bdc_business_field)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| field_code | VARCHAR(50) | N | - | UK | 字段编码，唯一标识 |
| field_name | VARCHAR(100) | N | - | - | 字段名称，如 登记时间 |
| field_type | VARCHAR(20) | N | - | - | 字段类型：text/number/date/enum/boolean |
| field_category | VARCHAR(50) | Y | - | - | 字段分类，如 时间类、金额类 |
| description | TEXT | Y | - | - | 字段描述，用于提示词生成 |
| validation_rule | VARCHAR(500) | Y | - | - | 验证规则正则 |
| example_value | VARCHAR(200) | Y | - | - | 示例值 |
| is_enum | BOOLEAN | Y | FALSE | - | 是否枚举类型 |
| enum_values | JSON | Y | - | - | 枚举值列表 ["值1", "值2"] |
| enum_description | TEXT | Y | - | - | 枚举值说明 |
| is_public | BOOLEAN | Y | TRUE | - | 是否全局共享 |
| division_id | BIGINT | Y | - | FK | 所属区县（私有字段） |
| is_active | BOOLEAN | Y | TRUE | - | 是否启用 |
| sort_order | INTEGER | Y | 0 | - | 排序号 |
| created_by | BIGINT | Y | - | FK | 创建人 |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |
| updated_at | TIMESTAMP TZ | Y | NOW() | - | 更新时间 |

**索引**: PRIMARY KEY (id), UNIQUE (field_code), INDEX (division_id), INDEX (field_type), INDEX (is_enum)

---

### 1.8 档案类型表 (bdc_archive_type)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| type_code | VARCHAR(50) | N | - | UK | 类型编码，如 MAINTENANCE_CONTRACT |
| type_name | VARCHAR(100) | N | - | - | 类型名称，如 买卖合同 |
| category | VARCHAR(50) | Y | - | - | 分类 |
| parent_code | VARCHAR(50) | Y | - | - | 父级类型编码 |
| match_keywords | JSON | Y | - | - | 匹配关键字 {"合同": 0, "契约": 1} |
| exclude_keywords | JSON | Y | - | - | 排除关键字 {"补充协议": 0, "变更": 1} |
| match_logic | VARCHAR(20) | Y | 'any' | - | 匹配逻辑：any/all |
| priority | INTEGER | Y | 0 | - | 档案类型优先级 |
| sort_order | INTEGER | Y | 0 | - | 排序号 |
| is_public | BOOLEAN | Y | TRUE | - | 是否全局共享 |
| division_id | BIGINT | Y | - | FK | 所属区县（私有类型） |
| is_active | BOOLEAN | Y | TRUE | - | 是否启用 |
| created_by | BIGINT | Y | - | FK | 创建人 |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |
| updated_at | TIMESTAMP TZ | Y | NOW() | - | 更新时间 |

**索引**: PRIMARY KEY (id), UNIQUE (type_code), INDEX (type_code), INDEX (division_id)

---

### 1.9 数据源配置表 (bdc_data_source)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| name | VARCHAR(100) | N | - | - | 数据源名称 |
| division_id | BIGINT | Y | - | FK | 所属区县 |
| is_public | BOOLEAN | Y | FALSE | - | 是否全局共享 |
| db_type | VARCHAR(20) | N | - | - | 数据库类型：oracle/sql_server/postgresql/mysql |
| host | VARCHAR(255) | N | - | - | 主机地址 |
| port | INTEGER | N | - | - | 端口 |
| database_name | VARCHAR(100) | N | - | - | 数据库名 |
| username | VARCHAR(100) | N | - | - | 连接用户名 |
| password_enc | VARCHAR(500) | N | - | - | 加密后的密码 |
| connection_url | VARCHAR(500) | Y | - | - | 完整连接URL |
| schema_name | VARCHAR(100) | Y | - | - | Schema名称 |
| is_active | BOOLEAN | Y | TRUE | - | 是否启用 |
| last_test_at | TIMESTAMP TZ | Y | - | - | 最后测试时间 |
| last_test_status | VARCHAR(20) | Y | - | - | 最后测试状态 |
| created_by | BIGINT | Y | - | FK | 创建人 |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |
| updated_at | TIMESTAMP TZ | Y | NOW() | - | 更新时间 |

**索引**: PRIMARY KEY (id), INDEX (division_id), INDEX (is_public)

---

### 1.10 数据源 SQL 模板表 (bdc_data_source_sql)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| data_source_id | BIGINT | N | - | FK | 数据源ID |
| source_type | VARCHAR(20) | N | - | - | 数据来源类型：1100/2020/1910 |
| archive_type | VARCHAR(50) | N | - | - | 档案类型编码 |
| sql_template | TEXT | N | - | - | SQL模板，支持参数占位符 |
| params_schema | JSON | Y | - | - | 参数Schema定义 |
| result_schema | JSON | Y | - | - | 结果Schema定义 |
| description | TEXT | Y | - | - | 描述 |
| is_active | BOOLEAN | Y | TRUE | - | 是否启用 |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |
| updated_at | TIMESTAMP TZ | Y | NOW() | - | 更新时间 |

**索引**: PRIMARY KEY (id), INDEX (data_source_id), INDEX (source_type, archive_type)

---

### 1.11 提示词模板表 (bdc_prompt_template)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| template_name | VARCHAR(100) | N | - | - | 模板名称 |
| template_type | VARCHAR(20) | N | - | - | 模板类型：system/user |
| content | TEXT | N | - | - | 提示词内容 |
| archive_type | VARCHAR(50) | Y | - | - | 关联档案类型（可选） |
| is_public | BOOLEAN | Y | TRUE | - | 是否全局共享 |
| division_id | BIGINT | Y | - | FK | 所属区县 |
| is_active | BOOLEAN | Y | TRUE | - | 是否启用 |
| created_by | BIGINT | Y | - | FK | 创建人 |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |
| updated_at | TIMESTAMP TZ | Y | NOW() | - | 更新时间 |

**索引**: PRIMARY KEY (id), INDEX (template_type), INDEX (archive_type)

---

### 1.12 OCR 模型配置表 (bdc_ocr_model)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| model_name | VARCHAR(100) | N | - | - | 模型名称 |
| provider | VARCHAR(20) | N | - | - | 提供方：internal/glm-ocr/paddleocr/aliyun/ceyuan/custom |
| endpoint_url | VARCHAR(500) | Y | - | - | API端点URL |
| request_headers | JSON | Y | - | - | 请求头配置 |
| auth_type | VARCHAR(20) | Y | - | - | 认证类型：none/api_key/basic |
| auth_config | JSON | Y | - | - | 认证配置 |
| timeout_seconds | INTEGER | Y | 30 | - | 超时秒数 |
| is_active | BOOLEAN | Y | TRUE | - | 是否启用 |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |
| updated_at | TIMESTAMP TZ | Y | NOW() | - | 更新时间 |

**索引**: PRIMARY KEY (id), INDEX (provider)

---

### 1.13 接口配置表 (bdc_interface_config)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| interface_code | VARCHAR(50) | N | - | UK | 接口编码 |
| interface_name | VARCHAR(100) | N | - | - | 接口名称 |
| interface_type | VARCHAR(20) | N | - | - | 接口类型：ocr/archive/storage |
| endpoint_url | VARCHAR(500) | N | - | - | 接口地址 |
| request_method | VARCHAR(10) | Y | 'POST' | - | 请求方法 |
| request_headers | JSON | Y | - | - | 请求头 |
| auth_type | VARCHAR(20) | Y | - | - | 认证类型 |
| auth_config | JSON | Y | - | - | 认证配置 |
| timeout_seconds | INTEGER | Y | 30 | - | 超时秒数 |
| retry_count | INTEGER | Y | 3 | - | 重试次数 |
| is_active | BOOLEAN | Y | TRUE | - | 是否启用 |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |
| updated_at | TIMESTAMP TZ | Y | NOW() | - | 更新时间 |

**索引**: PRIMARY KEY (id), UNIQUE (interface_code), INDEX (interface_code), INDEX (interface_type)

---

### 1.14 系统参数表 (bdc_system_param)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| param_key | VARCHAR(100) | N | - | UK | 参数键 |
| param_value | TEXT | N | - | - | 参数值 |
| param_type | VARCHAR(20) | Y | 'STRING' | - | 参数类型：STRING/NUMBER/BOOLEAN/JSON |
| description | TEXT | Y | - | - | 参数描述 |
| division_id | BIGINT | Y | - | FK | 所属区县（全局参数为空） |
| is_public | BOOLEAN | Y | TRUE | - | 是否全局共享 |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |
| updated_at | TIMESTAMP TZ | Y | NOW() | - | 更新时间 |

**索引**: PRIMARY KEY (id), UNIQUE (param_key), INDEX (param_key)

---

### 1.15 操作日志表 (bdc_audit_log)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| user_id | BIGINT | Y | - | FK | 操作用户 |
| division_id | BIGINT | Y | - | FK | 操作区县 |
| operation | VARCHAR(50) | N | - | - | 操作类型 |
| resource_type | VARCHAR(50) | N | - | - | 资源类型 |
| resource_id | BIGINT | Y | - | - | 资源ID |
| request_url | VARCHAR(500) | Y | - | - | 请求URL |
| request_method | VARCHAR(10) | Y | - | - | 请求方法 |
| request_params | JSON | Y | - | - | 请求参数 |
| response_status | INTEGER | Y | - | - | 响应状态码 |
| error_message | TEXT | Y | - | - | 错误信息 |
| ip_address | VARCHAR(45) | Y | - | - | IP地址 |
| user_agent | VARCHAR(500) | Y | - | - | User-Agent |
| duration_ms | INTEGER | Y | - | - | 执行耗时（毫秒） |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |

**索引**: PRIMARY KEY (id), INDEX (user_id), INDEX (division_id), INDEX (operation), INDEX (resource_type, resource_id), INDEX (created_at)

---

## 二、archive-api 实体（档案服务）

### 2.1 档案批次表 (bdc_archive_batch)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| batch_no | VARCHAR(50) | N | - | UK | 批次编号 |
| batch_name | VARCHAR(200) | N | - | - | 批次名称 |
| category | VARCHAR(20) | Y | 'registered' | - | 批次分类：registered/non_registered |
| division_id | BIGINT | N | - | FK | 所属区县 |
| data_source_id | BIGINT | Y | - | FK | 数据源ID |
| data_source_sql_id | BIGINT | Y | - | FK | SQL模板ID |
| source_type | VARCHAR(20) | N | - | - | 数据来源：1100/2020/1910 |
| archive_type | VARCHAR(50) | Y | - | - | 档案类型编码 |
| query_conditions | JSON | Y | - | - | 查询条件 |
| total_count | INTEGER | Y | 0 | - | 档案总数 |
| status | VARCHAR(20) | Y | 'PENDING' | - | 状态：PENDING/PROCESSING/COMPLETED/FAILED |
| created_by | BIGINT | Y | - | FK | 创建人 |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |
| updated_at | TIMESTAMP TZ | Y | NOW() | - | 更新时间 |

**索引**: PRIMARY KEY (id), UNIQUE (batch_no), INDEX (division_id), INDEX (status), INDEX (data_source_sql_id), INDEX (category)

---

### 2.2 档案表 (bdc_archive)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| business_id | VARCHAR(100) | N | - | - | 业务号 |
| business_type | VARCHAR(50) | N | - | - | 业务类型 |
| division_id | BIGINT | N | - | FK | 所属区县 |
| archive_type | VARCHAR(50) | N | - | - | 档案类型编码 |
| batch_id | BIGINT | Y | - | FK | 所属批次 |
| archive_code | VARCHAR(100) | Y | - | - | 档案编号 |
| archive_title | VARCHAR(200) | Y | - | - | 档案标题 |
| datasource | VARCHAR(20) | N | - | - | 数据来源：1100/2020/1910 |
| page_count | INTEGER | Y | 0 | - | 页数 |
| has_file | BOOLEAN | Y | FALSE | - | 是否有文件 |
| file_status | VARCHAR(20) | Y | 'PENDING' | - | 文件状态：PENDING/PROCESSING/COMPLETED/FAILED |
| preprocess_fail_reason | TEXT | Y | - | - | 预处理失败原因 |
| source_data | JSON | Y | - | - | 原始数据 |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |
| updated_at | TIMESTAMP TZ | Y | NOW() | - | 更新时间 |

**索引**: PRIMARY KEY (id), INDEX (business_id), INDEX (division_id), INDEX (archive_type), INDEX (batch_id), INDEX (datasource), INDEX (file_status), UNIQUE (business_id, archive_type, datasource, archive_code)

---

### 2.3 档案文件表 (bdc_archive_file)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| archive_id | BIGINT | N | - | FK | 档案ID |
| file_uuid | VARCHAR(100) | N | - | UK | 文件UUID |
| file_name | VARCHAR(255) | N | - | - | 原始文件名 |
| file_path | VARCHAR(500) | Y | - | - | 存储路径 |
| file_size | BIGINT | Y | - | - | 文件大小（字节） |
| file_type | VARCHAR(50) | Y | - | - | 文件类型：jpg/png/pdf |
| page_number | INTEGER | Y | 1 | - | 页码 |
| width | INTEGER | Y | - | - | 图片宽度（像素） |
| height | INTEGER | Y | - | - | 图片高度（像素） |
| dpi | INTEGER | Y | - | - | DPI |
| is_preprocessed | BOOLEAN | Y | FALSE | - | 是否已预处理 |
| preprocess_params | JSON | Y | - | - | 预处理参数 |
| storage_location | VARCHAR(50) | Y | - | - | 存储位置：minio/oss |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |
| updated_at | TIMESTAMP TZ | Y | NOW() | - | 更新时间 |

**索引**: PRIMARY KEY (id), UNIQUE (file_uuid), INDEX (archive_id)

---

### 2.4 业务来源表 (bdc_business_source)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| batch_id | BIGINT | N | - | FK | 批次ID |
| business_id | VARCHAR(100) | N | - | - | 业务号 |
| business_type | VARCHAR(50) | N | - | - | 业务类型 |
| datasource | VARCHAR(20) | N | - | - | 数据来源：1100/2020/1910 |
| imgno | VARCHAR(100) | Y | - | - | 图片编号（用于文件获取） |
| instid | BIGINT | Y | - | - | 实例ID（用于2020数据源） |
| img_urls | VARCHAR(500) | Y | - | - | 图片URL模板（用于1910数据源） |
| dyid | VARCHAR(100) | Y | - | - | 登记系统DYID |
| maintype_id | VARCHAR(50) | Y | - | - | 主类型ID |
| maintype_name | VARCHAR(100) | Y | - | - | 主类型名称 |
| subtype_id | VARCHAR(50) | Y | - | - | 子类型ID |
| subtype_name | VARCHAR(100) | Y | - | - | 子类型名称 |
| is_archive_gen | BOOLEAN | Y | FALSE | - | 是否已生成档案 |
| division_id | BIGINT | N | - | FK | 所属区县 |
| source_data | JSON | Y | - | - | 原始数据 |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |
| updated_at | TIMESTAMP TZ | Y | NOW() | - | 更新时间 |

**索引**: PRIMARY KEY (id), INDEX (batch_id), INDEX (business_id), INDEX (division_id), INDEX (datasource), INDEX (imgno), INDEX (instid), UNIQUE (batch_id, business_id, datasource)

---

## 三、ocr-api 实体（OCR服务）

### 3.1 OCR 模板表 (bdc_ocr_template)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| template_name | VARCHAR(100) | N | - | - | 模板名称 |
| division_id | BIGINT | N | - | FK | 所属区县 |
| archive_type | VARCHAR(50) | N | - | - | 档案类型编码 |
| archive_id | BIGINT | Y | - | FK | 关联档案ID（验证用） |
| is_public | BOOLEAN | Y | FALSE | - | 是否全局共享 |
| status | VARCHAR(20) | Y | 'DRAFT' | - | 状态：draft/official |
| reference_file_uuid | VARCHAR(100) | Y | - | - | 参考图片文件UUID |
| ocr_model_id | BIGINT | Y | - | FK | OCR模型ID |
| system_prompt | TEXT | Y | - | - | 系统提示词 |
| user_prompt | TEXT | Y | - | - | 用户提示词 |
| output_schema | JSON | N | - | - | JSON Schema定义 |
| current_version | INTEGER | Y | 1 | - | 当前版本号 |
| parent_id | BIGINT | Y | - | FK | 父模板ID（复制来源） |
| created_by | BIGINT | Y | - | FK | 创建人 |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |
| updated_at | TIMESTAMP TZ | Y | NOW() | - | 更新时间 |

**索引**: PRIMARY KEY (id), INDEX (division_id), INDEX (archive_type), INDEX (status), INDEX (archive_id)

---

### 3.2 模板版本表 (bdc_template_version)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| template_id | BIGINT | N | - | FK | 模板ID |
| version_number | VARCHAR(20) | N | - | - | 版本号，如1.0.0 |
| version | INTEGER | N | - | - | 版本序号 |
| change_type | VARCHAR(20) | Y | - | - | 变更类型：major/minor/patch |
| change_summary | TEXT | Y | - | - | 变更摘要 |
| change_reason | TEXT | Y | - | - | 变更原因 |
| snapshot_data | JSON | N | - | - | 模板完整快照 |
| created_by | BIGINT | Y | - | FK | 创建人 |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |
| is_active | BOOLEAN | Y | FALSE | - | 是否当前生效版本 |

**索引**: PRIMARY KEY (id), UNIQUE (template_id, version), INDEX (template_id), INDEX (is_active)

---

### 3.3 模板字段配置表 (bdc_template_field)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| version_id | BIGINT | N | - | FK | 版本ID |
| business_field_id | BIGINT | N | - | FK | 业务字段ID |
| field_priority | INTEGER | Y | 0 | - | 关键字优先级（字段内） |
| archive_type_priority | INTEGER | Y | 0 | - | 档案类型优先级（字段间） |
| is_required | BOOLEAN | Y | FALSE | - | 是否必填 |
| sort_order | INTEGER | Y | 0 | - | 排序号 |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |
| updated_at | TIMESTAMP TZ | Y | NOW() | - | 更新时间 |

**索引**: PRIMARY KEY (id), UNIQUE (version_id, business_field_id), INDEX (version_id), INDEX (business_field_id)

---

### 3.4 OCR 返回字段配置表 (bdc_ocr_return_field)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| template_field_id | BIGINT | N | - | FK | 模板字段ID |
| field_label | VARCHAR(100) | N | - | - | 字段显示名（中文） |
| field_name | VARCHAR(100) | N | - | - | 字段名称 |
| json_key | VARCHAR(100) | N | - | - | JSON中的key |
| priority | INTEGER | N | - | - | 优先级（数字越小越高） |
| description | TEXT | Y | - | - | 字段描述 |
| sort_order | INTEGER | Y | 0 | - | 排序号 |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |
| updated_at | TIMESTAMP TZ | Y | NOW() | - | 更新时间 |

**索引**: PRIMARY KEY (id), INDEX (template_field_id), INDEX (priority)

---

### 3.5 模板验证记录表 (bdc_template_validation)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| template_id | BIGINT | Y | - | FK | 模板ID（可能为空） |
| archive_id | BIGINT | N | - | FK | 验证用的档案ID |
| division_id | BIGINT | N | - | FK | 所属区县 |
| status | VARCHAR(20) | Y | 'PENDING' | - | 状态：PENDING/PROCESSING/SUCCESS/FAILED |
| ocr_result_json | JSON | Y | - | - | OCR原始结果 |
| mapped_result_json | JSON | Y | - | - | 映射后的业务字段结果 |
| satisfaction_rating | VARCHAR(20) | Y | - | - | 满意度：satisfied/neutral/unsatisfied |
| satisfaction_feedback | TEXT | Y | - | - | 满意度反馈/修改意见 |
| validated_by | BIGINT | Y | - | FK | 验证人 |
| validated_at | TIMESTAMP TZ | Y | - | - | 验证时间 |
| created_by | BIGINT | Y | - | FK | 创建人 |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |
| updated_at | TIMESTAMP TZ | Y | NOW() | - | 更新时间 |

**索引**: PRIMARY KEY (id), INDEX (template_id), INDEX (archive_id), INDEX (status)

---

### 3.6 OCR 任务表 (bdc_ocr_task)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| task_no | VARCHAR(50) | N | - | UK | 任务编号 |
| division_id | BIGINT | N | - | FK | 所属区县 |
| task_type | VARCHAR(20) | N | - | - | 任务类型：SINGLE/BATCH |
| task_mode | VARCHAR(20) | N | - | - | 任务模式：MANUAL/AUTO |
| business_id | VARCHAR(100) | Y | - | - | 业务号（单业务任务） |
| batch_id | BIGINT | Y | - | FK | 批次ID（批量任务） |
| archive_type | VARCHAR(50) | Y | - | - | 档案类型 |
| template_id | BIGINT | Y | - | FK | 使用模板 |
| template_version_id | BIGINT | Y | - | FK | 使用模板版本 |
| total_count | INTEGER | Y | 0 | - | 总数量 |
| completed_count | INTEGER | Y | 0 | - | 已完成数量 |
| success_count | INTEGER | Y | 0 | - | 成功数量 |
| failed_count | INTEGER | Y | 0 | - | 失败数量 |
| cancelled_count | INTEGER | Y | 0 | - | 取消数量 |
| status | VARCHAR(20) | Y | 'PENDING' | - | 状态 |
| progress | NUMERIC(5,2) | Y | 0 | - | 进度百分比 |
| priority | INTEGER | Y | 0 | - | 优先级 |
| speed_limit | INTEGER | Y | - | - | 限速（每分钟） |
| scheduled_at | TIMESTAMP TZ | Y | - | - | 计划执行时间 |
| started_at | TIMESTAMP TZ | Y | - | - | 开始时间 |
| completed_at | TIMESTAMP TZ | Y | - | - | 完成时间 |
| created_by | BIGINT | Y | - | FK | 创建人 |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |
| updated_at | TIMESTAMP TZ | Y | NOW() | - | 更新时间 |

**索引**: PRIMARY KEY (id), UNIQUE (task_no), INDEX (division_id), INDEX (status), INDEX (batch_id), INDEX (template_version_id)

---

### 3.7 OCR 子任务表 (bdc_ocr_subtask)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| task_id | BIGINT | N | - | FK | 任务ID |
| subtask_no | VARCHAR(50) | N | - | UK | 子任务编号 |
| business_id | VARCHAR(100) | N | - | - | 业务号 |
| archive_id | BIGINT | Y | - | FK | 档案ID |
| archive_type | VARCHAR(50) | N | - | - | 档案类型 |
| template_version_id | BIGINT | Y | - | FK | 使用模板版本 |
| file_uuids | TEXT | Y | - | - | 处理的文件UUID列表（逗号分隔） |
| page_count | INTEGER | Y | 0 | - | 页数 |
| status | VARCHAR(20) | Y | 'PENDING' | - | 状态：PENDING/PROCESSING/COMPLETED/FAILED |
| retry_count | INTEGER | Y | 0 | - | 重试次数 |
| max_retry | INTEGER | Y | 3 | - | 最大重试次数 |
| error_message | TEXT | Y | - | - | 错误信息 |
| queue_name | VARCHAR(100) | Y | - | - | 队列名称 |
| queued_at | TIMESTAMP TZ | Y | - | - | 入队时间 |
| started_at | TIMESTAMP TZ | Y | - | - | 开始处理时间 |
| completed_at | TIMESTAMP TZ | Y | - | - | 完成时间 |
| processing_time | INTEGER | Y | - | - | 处理耗时（毫秒） |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |
| updated_at | TIMESTAMP TZ | Y | NOW() | - | 更新时间 |

**索引**: PRIMARY KEY (id), UNIQUE (subtask_no), INDEX (task_id), INDEX (business_id), INDEX (status), INDEX (queue_name)

---

### 3.8 OCR 历史任务表 (bdc_ocr_task_his)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| original_task_id | BIGINT | N | - | - | 原任务ID |
| task_no | VARCHAR(50) | N | - | - | 任务编号 |
| division_id | BIGINT | N | - | - | 所属区县 |
| task_type | VARCHAR(20) | N | - | - | 任务类型 |
| task_mode | VARCHAR(20) | N | - | - | 任务模式 |
| business_id | VARCHAR(100) | Y | - | - | 业务号 |
| batch_id | BIGINT | Y | - | - | 批次ID |
| archive_type | VARCHAR(50) | Y | - | - | 档案类型 |
| template_id | BIGINT | Y | - | - | 使用模板 |
| template_version_id | BIGINT | Y | - | - | 使用模板版本 |
| total_count | INTEGER | Y | 0 | - | 总数量 |
| completed_count | INTEGER | Y | 0 | - | 已完成数量 |
| success_count | INTEGER | Y | 0 | - | 成功数量 |
| failed_count | INTEGER | Y | 0 | - | 失败数量 |
| cancelled_count | INTEGER | Y | 0 | - | 取消数量 |
| status | VARCHAR(20) | Y | - | - | 最终状态 |
| progress | NUMERIC(5,2) | Y | 0 | - | 进度 |
| started_at | TIMESTAMP TZ | Y | - | - | 开始时间 |
| completed_at | TIMESTAMP TZ | Y | - | - | 完成时间 |
| created_by | BIGINT | Y | - | - | 创建人 |
| created_at | TIMESTAMP TZ | Y | - | - | 原创建时间 |
| archived_at | TIMESTAMP TZ | Y | NOW() | - | 归档时间 |

**索引**: PRIMARY KEY (id), INDEX (division_id), INDEX (archived_at)

---

### 3.9 OCR 历史子任务表 (bdc_ocr_subtask_his)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| original_subtask_id | BIGINT | N | - | - | 原子任务ID |
| task_id | BIGINT | N | - | - | 所属历史主任务ID |
| subtask_no | VARCHAR(50) | N | - | - | 子任务编号 |
| business_id | VARCHAR(100) | N | - | - | 业务号 |
| archive_id | BIGINT | Y | - | - | 档案ID |
| archive_type | VARCHAR(50) | N | - | - | 档案类型 |
| template_version_id | BIGINT | Y | - | - | 使用模板版本 |
| file_uuids | TEXT | Y | - | - | 处理的文件UUID列表 |
| page_count | INTEGER | Y | 0 | - | 页数 |
| status | VARCHAR(20) | Y | - | - | 最终状态 |
| retry_count | INTEGER | Y | 0 | - | 重试次数 |
| error_message | TEXT | Y | - | - | 错误信息 |
| started_at | TIMESTAMP TZ | Y | - | - | 开始处理时间 |
| completed_at | TIMESTAMP TZ | Y | - | - | 完成时间 |
| processing_time | INTEGER | Y | - | - | 处理耗时（毫秒） |
| created_at | TIMESTAMP TZ | Y | - | - | 原创建时间 |
| archived_at | TIMESTAMP TZ | Y | NOW() | - | 归档时间 |

**索引**: PRIMARY KEY (id), INDEX (task_id), INDEX (archived_at)

---

### 3.10 OCR 结果表 (bdc_ocr_result)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| subtask_id | BIGINT | N | - | FK | 子任务ID |
| business_id | VARCHAR(100) | N | - | - | 业务号 |
| business_type | VARCHAR(50) | N | - | - | 业务类型 |
| division_id | BIGINT | N | - | FK | 所属区县 |
| archive_id | BIGINT | Y | - | FK | 档案ID |
| archive_type | VARCHAR(50) | N | - | - | 档案类型 |
| archive_file_uuids | TEXT | Y | - | - | 档案文件UUID列表 |
| archive_code | VARCHAR(100) | Y | - | - | 档案编号 |
| template_version_id | BIGINT | Y | - | FK | 使用模板版本 |
| ocr_result_json | JSON | N | - | - | OCR原始结果JSON |
| field_name | VARCHAR(100) | N | - | - | 字段名称 |
| field_value | TEXT | Y | - | - | 字段值 |
| field_source | VARCHAR(100) | Y | - | - | 字段来源（OCR返回字段名） |
| field_priority | INTEGER | Y | - | - | 字段优先级 |
| field_bbox | JSON | Y | - | - | 字段位置坐标 {x,y,width,height,page}（相对坐标0-1） |
| field_page | INTEGER | Y | - | - | 所在页码 |
| audit_user_id | BIGINT | Y | - | FK | 审核人 |
| audit_status | VARCHAR(20) | Y | - | - | 审核状态 |
| audit_passed | BOOLEAN | Y | - | - | 审核是否通过 |
| audit_reject_reason | TEXT | Y | - | - | 审核拒绝原因 |
| audit_at | TIMESTAMP TZ | Y | - | - | 审核时间 |
| is_synced | BOOLEAN | Y | FALSE | - | 是否已同步 |
| synced_at | TIMESTAMP TZ | Y | - | - | 同步时间 |
| sync_fail_reason | TEXT | Y | - | - | 同步失败原因 |
| version | INTEGER | Y | 1 | - | 版本号 |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |
| updated_at | TIMESTAMP TZ | Y | NOW() | - | 更新时间 |

**索引**: PRIMARY KEY (id), INDEX (subtask_id), INDEX (business_id), INDEX (division_id), INDEX (archive_id), INDEX (field_name), INDEX (audit_status), INDEX (is_synced)

---

### 3.11 字段冲突记录表 (bdc_field_conflict)

| 字段名 | 类型 | 可空 | 默认值 | 索引 | 说明 |
|--------|------|------|--------|------|------|
| id | BIGINT | N | - | PK | 主键 |
| business_id | VARCHAR(100) | N | - | - | 业务号 |
| division_id | BIGINT | N | - | FK | 所属区县 |
| field_name | VARCHAR(100) | N | - | - | 字段名称 |
| conflict_values | JSON | N | - | - | 冲突值列表 [{source, value, confidence}] |
| selected_value | TEXT | N | - | - | 选中的值 |
| selected_source | VARCHAR(100) | Y | - | - | 选中值来源 |
| select_reason | VARCHAR(50) | Y | - | - | 选择原因：priority/confidence/manual |
| manual_override | BOOLEAN | Y | FALSE | - | 是否人工覆盖 |
| override_user_id | BIGINT | Y | - | FK | 覆盖操作人 |
| audit_log | JSON | Y | - | - | 审计日志 |
| created_at | TIMESTAMP TZ | Y | NOW() | - | 创建时间 |
| updated_at | TIMESTAMP TZ | Y | NOW() | - | 更新时间 |

**索引**: PRIMARY KEY (id), INDEX (business_id), INDEX (field_name), INDEX (division_id)

---

## 四、索引汇总

### 4.1 main-api 索引

| 表名 | 索引名 | 类型 | 字段 |
|------|--------|------|------|
| bdc_division | pk_division | PRIMARY | id |
| bdc_division | uk_division_code | UNIQUE | division_code |
| bdc_user | pk_user | PRIMARY | id |
| bdc_user | uk_username | UNIQUE | username |
| bdc_user | idx_username | INDEX | username |
| bdc_role | pk_role | PRIMARY | id |
| bdc_role | uk_role_code | UNIQUE | role_code |
| bdc_role | idx_role_code | INDEX | role_code |
| bdc_user_division | pk_user_division | PRIMARY | id |
| bdc_user_division | uk_user_division | UNIQUE | user_id, division_id |
| bdc_user_division | idx_user | INDEX | user_id |
| bdc_user_division | idx_division | INDEX | division_id |
| bdc_permission | pk_permission | PRIMARY | id |
| bdc_permission | uk_perm_code | UNIQUE | perm_code |
| bdc_permission | idx_perm_code | INDEX | perm_code |
| bdc_role_permission | pk_role_permission | PRIMARY | id |
| bdc_role_permission | uk_role_permission | UNIQUE | role_id, permission_id |
| bdc_role_permission | idx_role | INDEX | role_id |
| bdc_business_field | pk_business_field | PRIMARY | id |
| bdc_business_field | uk_field_code | UNIQUE | field_code |
| bdc_business_field | idx_division | INDEX | division_id |
| bdc_business_field | idx_field_type | INDEX | field_type |
| bdc_business_field | idx_enum | INDEX | is_enum |
| bdc_archive_type | pk_archive_type | PRIMARY | id |
| bdc_archive_type | uk_type_code | UNIQUE | type_code |
| bdc_archive_type | idx_type_code | INDEX | type_code |
| bdc_archive_type | idx_division | INDEX | division_id |
| bdc_data_source | pk_data_source | PRIMARY | id |
| bdc_data_source | idx_division | INDEX | division_id |
| bdc_data_source | idx_public | INDEX | is_public |
| bdc_data_source_sql | pk_data_source_sql | PRIMARY | id |
| bdc_data_source_sql | idx_source | INDEX | data_source_id |
| bdc_data_source_sql | idx_type | INDEX | source_type, archive_type |
| bdc_interface_config | pk_interface_config | PRIMARY | id |
| bdc_interface_config | uk_interface_code | UNIQUE | interface_code |
| bdc_interface_config | idx_code | INDEX | interface_code |
| bdc_interface_config | idx_type | INDEX | interface_type |
| bdc_system_param | pk_system_param | PRIMARY | id |
| bdc_system_param | uk_param_key | UNIQUE | param_key |
| bdc_system_param | idx_key | INDEX | param_key |
| bdc_audit_log | pk_audit_log | PRIMARY | id |
| bdc_audit_log | idx_user | INDEX | user_id |
| bdc_audit_log | idx_division | INDEX | division_id |
| bdc_audit_log | idx_operation | INDEX | operation |
| bdc_audit_log | idx_resource | INDEX | resource_type, resource_id |
| bdc_audit_log | idx_created | INDEX | created_at |

### 4.2 archive-api 索引

| 表名 | 索引名 | 类型 | 字段 |
|------|--------|------|------|
| bdc_archive_batch | pk_archive_batch | PRIMARY | id |
| bdc_archive_batch | uk_batch_no | UNIQUE | batch_no |
| bdc_archive_batch | idx_division | INDEX | division_id |
| bdc_archive_batch | idx_status | INDEX | status |
| bdc_archive_batch | idx_source_sql | INDEX | data_source_sql_id |
| bdc_archive_batch | idx_category | INDEX | category |
| bdc_archive | pk_archive | PRIMARY | id |
| bdc_archive | uk_archive | UNIQUE | business_id, archive_type, datasource, archive_code |
| bdc_archive | idx_business | INDEX | business_id |
| bdc_archive | idx_division | INDEX | division_id |
| bdc_archive | idx_type | INDEX | archive_type |
| bdc_archive | idx_batch | INDEX | batch_id |
| bdc_archive | idx_datasource | INDEX | datasource |
| bdc_archive | idx_file_status | INDEX | file_status |
| bdc_archive_file | pk_archive_file | PRIMARY | id |
| bdc_archive_file | uk_file_uuid | UNIQUE | file_uuid |
| bdc_archive_file | idx_archive | INDEX | archive_id |
| bdc_business_source | pk_business_source | PRIMARY | id |
| bdc_business_source | uk_business_source | UNIQUE | batch_id, business_id, datasource |
| bdc_business_source | idx_batch | INDEX | batch_id |
| bdc_business_source | idx_business | INDEX | business_id |
| bdc_business_source | idx_division | INDEX | division_id |
| bdc_business_source | idx_datasource | INDEX | datasource |
| bdc_business_source | idx_imgno | INDEX | imgno |
| bdc_business_source | idx_instid | INDEX | instid |

### 4.3 ocr-api 索引

| 表名 | 索引名 | 类型 | 字段 |
|------|--------|------|------|
| bdc_ocr_template | pk_ocr_template | PRIMARY | id |
| bdc_ocr_template | idx_division | INDEX | division_id |
| bdc_ocr_template | idx_archive_type | INDEX | archive_type |
| bdc_ocr_template | idx_status | INDEX | status |
| bdc_ocr_template | idx_archive | INDEX | archive_id |
| bdc_template_version | pk_template_version | PRIMARY | id |
| bdc_template_version | uk_version | UNIQUE | template_id, version |
| bdc_template_version | idx_template | INDEX | template_id |
| bdc_template_version | idx_active | INDEX | is_active |
| bdc_template_field | pk_template_field | PRIMARY | id |
| bdc_template_field | uk_template_field | UNIQUE | version_id, business_field_id |
| bdc_template_field | idx_version | INDEX | version_id |
| bdc_template_field | idx_business | INDEX | business_field_id |
| bdc_ocr_return_field | pk_ocr_return_field | PRIMARY | id |
| bdc_ocr_return_field | idx_template_field | INDEX | template_field_id |
| bdc_ocr_return_field | idx_priority | INDEX | priority |
| bdc_template_validation | pk_template_validation | PRIMARY | id |
| bdc_template_validation | idx_template | INDEX | template_id |
| bdc_template_validation | idx_archive | INDEX | archive_id |
| bdc_template_validation | idx_status | INDEX | status |
| bdc_ocr_task | pk_ocr_task | PRIMARY | id |
| bdc_ocr_task | uk_task_no | UNIQUE | task_no |
| bdc_ocr_task | idx_division | INDEX | division_id |
| bdc_ocr_task | idx_status | INDEX | status |
| bdc_ocr_task | idx_batch | INDEX | batch_id |
| bdc_ocr_task | idx_template_version | INDEX | template_version_id |
| bdc_ocr_subtask | pk_ocr_subtask | PRIMARY | id |
| bdc_ocr_subtask | uk_subtask_no | UNIQUE | subtask_no |
| bdc_ocr_subtask | idx_task | INDEX | task_id |
| bdc_ocr_subtask | idx_business | INDEX | business_id |
| bdc_ocr_subtask | idx_status | INDEX | status |
| bdc_ocr_subtask | idx_queue | INDEX | queue_name |
| bdc_ocr_task_his | pk_ocr_task_his | PRIMARY | id |
| bdc_ocr_task_his | idx_division | INDEX | division_id |
| bdc_ocr_task_his | idx_archived | INDEX | archived_at |
| bdc_ocr_subtask_his | pk_ocr_subtask_his | PRIMARY | id |
| bdc_ocr_subtask_his | idx_task | INDEX | task_id |
| bdc_ocr_subtask_his | idx_archived | INDEX | archived_at |
| bdc_ocr_result | pk_ocr_result | PRIMARY | id |
| bdc_ocr_result | idx_subtask | INDEX | subtask_id |
| bdc_ocr_result | idx_business | INDEX | business_id |
| bdc_ocr_result | idx_division | INDEX | division_id |
| bdc_ocr_result | idx_archive | INDEX | archive_id |
| bdc_ocr_result | idx_field | INDEX | field_name |
| bdc_ocr_result | idx_audit | INDEX | audit_status |
| bdc_ocr_result | idx_sync | INDEX | is_synced |
| bdc_field_conflict | pk_field_conflict | PRIMARY | id |
| bdc_field_conflict | idx_business | INDEX | business_id |
| bdc_field_conflict | idx_field | INDEX | field_name |
| bdc_field_conflict | idx_division | INDEX | division_id |

---

## 五、字段类型映射

### 5.1 PostgreSQL 到 Python/SQLModel 映射

| PostgreSQL 类型 | Python/SQLModel 类型 | 用途 |
|-----------------|---------------------|------|
| BIGINT | int | 主键、外键、整数 |
| VARCHAR(n) | str | 字符串编码、名称 |
| TEXT | str | 长文本、提示词、SQL |
| BOOLEAN | bool | 状态标志 |
| INTEGER | int | 计数、排序、优先级 |
| NUMERIC(p,s) | Decimal | 进度百分比、金额 |
| JSON | Dict[str, Any] | 配置、坐标、枚举值 |
| TIMESTAMP WITH TIME ZONE | datetime | 时间戳 |

### 5.2 JSON 字段格式规范

#### BBox 坐标格式
```json
{
  "x": 0.15,
  "y": 0.25,
  "width": 0.30,
  "height": 0.10,
  "page": 1
}
```

#### 枚举值格式
```json
["房改房（成本价）", "房改房（优惠价）", "房改房（标准价）"]
```

#### JSON Schema 格式
```json
{
  "name": "SchemaModel",
  "strict": true,
  "schema": {
    "type": "object",
    "properties": {
      "登记时间": {
        "type": "string",
        "description": "...",
        "pattern": "^\\d{4}-\\d{2}-\\d{2}$"
      }
    },
    "required": ["登记时间"],
    "additionalProperties": false
  }
}
```

#### 冲突值格式
```json
[
  {"source": "申请日期", "value": "2024-01-10", "confidence": 0.98},
  {"source": "受理日期", "value": "2024-01-11", "confidence": 0.95}
]
```

---

## 六、实体统计

| 服务 | 实体数量 | 实体列表 |
|------|----------|----------|
| main-api | 15 | division, user, role, user_division, permission, role_permission, business_field, archive_type, data_source, data_source_sql, prompt_template, ocr_model, interface_config, system_param, audit_log |
| archive-api | 4 | archive_batch, archive, archive_file, business_source |
| ocr-api | 11 | ocr_template, template_version, template_field, ocr_return_field, template_validation, ocr_task, ocr_subtask, ocr_task_his, ocr_subtask_his, ocr_result, field_conflict |
| **合计** | **30** | - |

---

**文档版本**: 1.1
**创建时间**: 2026-03-17
**最后更新**: 2026-05-07
**更新内容**: 添加 exclude_keywords 字段到 archive_type，添加 category 字段到 archive_batch，添加 imgno/instid/img_urls 字段到 business_source
