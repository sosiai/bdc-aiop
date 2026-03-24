# 数据治理模块 - 完整 ERD 图

> **文档信息**
> - 版本: 1.0
> - 创建时间: 2026-03-22
> - 工具: Mermaid erDiagram
> - 范围: 数据治理 OCR 平台完整实体关系

---

## 图例说明

```
服务归属颜色标注：
🟦 main-api    - 平台层（用户、权限、配置）
🟨 archive-api - 档案服务（档案、批次、文件）
🟩 ocr-api     - OCR服务（模板、任务、结果）
```

---

## 一、完整 ERD 图

```mermaid
erDiagram
    %% ============================================
    %% main-api 实体（平台层）- 蓝色系
    %% ============================================

    BDC_DIVISION {
        BIGINT id PK "主键"
        VARCHAR division_code UK "区县编码"
        VARCHAR division_name "区县名称"
        BIGINT parent_id FK "父级区县"
        INTEGER level "层级"
        BOOLEAN is_active "是否启用"
    }

    BDC_USER {
        BIGINT id PK "主键"
        VARCHAR username UK "登录账号"
        VARCHAR password_hash "密码哈希"
        VARCHAR real_name "真实姓名"
        VARCHAR email "邮箱"
        VARCHAR phone "手机号"
        BOOLEAN is_active "是否启用"
    }

    BDC_ROLE {
        BIGINT id PK "主键"
        VARCHAR role_code UK "角色编码"
        VARCHAR role_name "角色名称"
        BOOLEAN is_system "系统内置"
    }

    BDC_PERMISSION {
        BIGINT id PK "主键"
        VARCHAR perm_code UK "权限编码"
        VARCHAR perm_name "权限名称"
        VARCHAR resource_type "资源类型"
        VARCHAR action "操作类型"
    }

    BDC_USER_DIVISION {
        BIGINT id PK "主键"
        BIGINT user_id FK "用户ID"
        BIGINT division_id FK "区县ID"
        BIGINT role_id FK "角色ID"
        BOOLEAN is_primary "主区县"
    }

    BDC_ROLE_PERMISSION {
        BIGINT id PK "主键"
        BIGINT role_id FK "角色ID"
        BIGINT permission_id FK "权限ID"
    }

    BDC_BUSINESS_FIELD {
        BIGINT id PK "主键"
        VARCHAR field_code UK "字段编码"
        VARCHAR field_name "字段名称"
        VARCHAR field_type "字段类型"
        BOOLEAN is_enum "是否枚举"
        JSON enum_values "枚举值列表"
        BOOLEAN is_public "全局共享"
        BIGINT division_id FK "所属区县"
    }

    BDC_ARCHIVE_TYPE {
        BIGINT id PK "主键"
        VARCHAR type_code UK "类型编码"
        VARCHAR type_name "类型名称"
        JSON match_keywords "匹配关键字"
        VARCHAR match_logic "匹配逻辑"
        INTEGER priority "优先级"
        BOOLEAN is_public "全局共享"
        BIGINT division_id FK "所属区县"
    }

    BDC_DATA_SOURCE {
        BIGINT id PK "主键"
        VARCHAR name "数据源名称"
        VARCHAR db_type "数据库类型"
        VARCHAR host "主机地址"
        INTEGER port "端口"
        VARCHAR password_enc "加密密码"
        BOOLEAN is_public "全局共享"
        BIGINT division_id FK "所属区县"
    }

    BDC_DATA_SOURCE_SQL {
        BIGINT id PK "主键"
        BIGINT data_source_id FK "数据源ID"
        VARCHAR source_type "数据来源类型"
        VARCHAR archive_type "档案类型"
        TEXT sql_template "SQL模板"
    }

    BDC_PROMPT_TEMPLATE {
        BIGINT id PK "主键"
        VARCHAR template_name "模板名称"
        VARCHAR template_type "模板类型"
        TEXT content "提示词内容"
        VARCHAR archive_type "档案类型"
        BOOLEAN is_public "全局共享"
    }

    BDC_OCR_MODEL {
        BIGINT id PK "主键"
        VARCHAR model_name "模型名称"
        VARCHAR provider "提供方"
        VARCHAR endpoint_url "API地址"
        JSON auth_config "认证配置"
    }

    BDC_INTERFACE_CONFIG {
        BIGINT id PK "主键"
        VARCHAR interface_code UK "接口编码"
        VARCHAR interface_name "接口名称"
        VARCHAR interface_type "接口类型"
        VARCHAR endpoint_url "接口地址"
    }

    BDC_SYSTEM_PARAM {
        BIGINT id PK "主键"
        VARCHAR param_key UK "参数键"
        TEXT param_value "参数值"
        VARCHAR param_type "参数类型"
    }

    BDC_AUDIT_LOG {
        BIGINT id PK "主键"
        BIGINT user_id FK "用户ID"
        VARCHAR operation "操作类型"
        VARCHAR resource_type "资源类型"
        JSON request_params "请求参数"
        TIMESTAMP created_at "创建时间"
    }

    %% ============================================
    %% archive-api 实体（档案服务）- 黄色系
    %% ============================================

    BDC_ARCHIVE_BATCH {
        BIGINT id PK "主键"
        VARCHAR batch_no UK "批次编号"
        VARCHAR batch_name "批次名称"
        BIGINT data_source_id FK "数据源ID"
        BIGINT data_source_sql_id FK "SQL模板ID"
        VARCHAR source_type "数据来源类型"
        INTEGER total_count "档案总数"
        VARCHAR status "状态"
        BIGINT division_id FK "所属区县"
    }

    BDC_ARCHIVE {
        BIGINT id PK "主键"
        VARCHAR business_id "业务号"
        VARCHAR business_type "业务类型"
        VARCHAR archive_type "档案类型"
        BIGINT batch_id FK "批次ID"
        INTEGER page_count "页数"
        VARCHAR file_status "文件状态"
        BIGINT division_id FK "所属区县"
    }

    BDC_ARCHIVE_FILE {
        BIGINT id PK "主键"
        BIGINT archive_id FK "档案ID"
        VARCHAR file_uuid UK "文件UUID"
        VARCHAR file_name "文件名"
        INTEGER page_number "页码"
        BOOLEAN is_preprocessed "是否预处理"
        JSON preprocess_params "预处理参数"
    }

    BDC_BUSINESS_SOURCE {
        BIGINT id PK "主键"
        BIGINT batch_id FK "批次ID"
        VARCHAR business_id "业务号"
        VARCHAR datasource "数据来源"
        VARCHAR dyid "登记系统DYID"
        BOOLEAN is_archive_gen "已生成档案"
        BIGINT division_id FK "所属区县"
    }

    %% ============================================
    %% ocr-api 实体（OCR服务）- 绿色系
    %% ============================================

    BDC_OCR_TEMPLATE {
        BIGINT id PK "主键"
        VARCHAR template_name "模板名称"
        VARCHAR archive_type "档案类型"
        BIGINT archive_id FK "档案ID"
        VARCHAR status "状态"
        BIGINT ocr_model_id FK "OCR模型ID"
        TEXT system_prompt "系统提示词"
        TEXT user_prompt "用户提示词"
        JSON output_schema "JSON Schema"
        INTEGER current_version "当前版本"
        BOOLEAN is_public "全局共享"
        BIGINT division_id FK "所属区县"
    }

    BDC_TEMPLATE_VERSION {
        BIGINT id PK "主键"
        BIGINT template_id FK "模板ID"
        VARCHAR version_number "版本号"
        INTEGER version "版本序号"
        VARCHAR change_type "变更类型"
        JSON snapshot_data "快照数据"
        BOOLEAN is_active "生效版本"
    }

    BDC_TEMPLATE_FIELD {
        BIGINT id PK "主键"
        BIGINT version_id FK "版本ID"
        BIGINT business_field_id FK "业务字段ID"
        INTEGER field_priority "关键字优先级"
        INTEGER archive_type_priority "档案类型优先级"
        BOOLEAN is_required "是否必填"
    }

    BDC_OCR_RETURN_FIELD {
        BIGINT id PK "主键"
        BIGINT template_field_id FK "模板字段ID"
        VARCHAR field_label "字段显示名"
        VARCHAR json_key "JSON Key"
        INTEGER priority "优先级"
    }

    BDC_TEMPLATE_VALIDATION {
        BIGINT id PK "主键"
        BIGINT template_id FK "模板ID"
        BIGINT archive_id FK "档案ID"
        VARCHAR status "状态"
        JSON ocr_result_json "OCR结果"
        VARCHAR satisfaction_rating "满意度"
        TEXT satisfaction_feedback "反馈意见"
        BIGINT validated_by FK "验证人"
    }

    BDC_OCR_TASK {
        BIGINT id PK "主键"
        VARCHAR task_no UK "任务编号"
        VARCHAR task_type "任务类型"
        VARCHAR task_mode "任务模式"
        BIGINT batch_id FK "批次ID"
        BIGINT template_id FK "模板ID"
        BIGINT template_version_id FK "模板版本ID"
        INTEGER total_count "总数量"
        VARCHAR status "状态"
        NUMERIC progress "进度"
        BIGINT division_id FK "所属区县"
    }

    BDC_OCR_SUBTASK {
        BIGINT id PK "主键"
        BIGINT task_id FK "任务ID"
        VARCHAR subtask_no UK "子任务编号"
        VARCHAR business_id "业务号"
        BIGINT archive_id FK "档案ID"
        BIGINT template_version_id FK "模板版本ID"
        VARCHAR status "状态"
        INTEGER retry_count "重试次数"
        VARCHAR queue_name "队列名"
    }

    BDC_OCR_TASK_HIS {
        BIGINT id PK "主键"
        BIGINT original_task_id "原任务ID"
        VARCHAR task_no "任务编号"
        VARCHAR status "最终状态"
        TIMESTAMP archived_at "归档时间"
    }

    BDC_OCR_SUBTASK_HIS {
        BIGINT id PK "主键"
        BIGINT original_subtask_id "原子任务ID"
        BIGINT task_id FK "历史任务ID"
        VARCHAR subtask_no "子任务编号"
        VARCHAR status "最终状态"
        TIMESTAMP archived_at "归档时间"
    }

    BDC_OCR_RESULT {
        BIGINT id PK "主键"
        BIGINT subtask_id FK "子任务ID"
        VARCHAR business_id "业务号"
        VARCHAR field_name "字段名称"
        TEXT field_value "字段值"
        JSON field_bbox "位置坐标"
        INTEGER field_page "页码"
        VARCHAR audit_status "审核状态"
        BOOLEAN is_synced "是否同步"
        BIGINT division_id FK "所属区县"
    }

    BDC_FIELD_CONFLICT {
        BIGINT id PK "主键"
        VARCHAR business_id "业务号"
        VARCHAR field_name "字段名称"
        JSON conflict_values "冲突值列表"
        TEXT selected_value "选中值"
        VARCHAR select_reason "选择原因"
        BIGINT division_id FK "所属区县"
    }

    %% ============================================
    %% 关系定义
    %% ============================================

    %% 区县与用户关系
    BDC_DIVISION ||--o{ BDC_USER : "包含用户"
    BDC_DIVISION ||--o{ BDC_USER_DIVISION : "区县关联"
    BDC_USER ||--o{ BDC_USER_DIVISION : "多区县"
    BDC_USER ||--o{ BDC_ROLE : "拥有角色"
    BDC_ROLE ||--o{ BDC_ROLE_PERMISSION : "拥有权限"
    BDC_PERMISSION ||--o{ BDC_ROLE_PERMISSION : "被角色拥有"

    %% 区县与业务数据关系
    BDC_DIVISION ||--o{ BDC_BUSINESS_FIELD : "定义字段"
    BDC_DIVISION ||--o{ BDC_ARCHIVE_TYPE : "定义类型"
    BDC_DIVISION ||--o{ BDC_DATA_SOURCE : "配置数据源"
    BDC_DIVISION ||--o{ BDC_ARCHIVE_BATCH : "创建批次"
    BDC_DIVISION ||--o{ BDC_ARCHIVE : "包含档案"
    BDC_DIVISION ||--o{ BDC_BUSINESS_SOURCE : "业务来源"
    BDC_DIVISION ||--o{ BDC_OCR_TEMPLATE : "创建模板"
    BDC_DIVISION ||--o{ BDC_OCR_TASK : "创建任务"
    BDC_DIVISION ||--o{ BDC_OCR_RESULT : "产生结果"
    BDC_DIVISION ||--o{ BDC_FIELD_CONFLICT : "字段冲突"
    BDC_DIVISION ||--o{ BDC_AUDIT_LOG : "操作日志"

    %% 数据源关系
    BDC_DATA_SOURCE ||--o{ BDC_DATA_SOURCE_SQL : "包含SQL"
    BDC_DATA_SOURCE ||--o{ BDC_ARCHIVE_BATCH : "作为来源"
    BDC_DATA_SOURCE_SQL ||--o{ BDC_ARCHIVE_BATCH : "定义查询"

    %% 批次与档案关系
    BDC_ARCHIVE_BATCH ||--o{ BDC_BUSINESS_SOURCE : "包含业务"
    BDC_ARCHIVE_BATCH ||--o{ BDC_ARCHIVE : "包含档案"
    BDC_ARCHIVE_BATCH ||--o{ BDC_OCR_TASK : "创建任务"
    BDC_BUSINESS_SOURCE ||--o{ BDC_ARCHIVE : "产生档案"

    %% 档案与文件关系
    BDC_ARCHIVE ||--o{ BDC_ARCHIVE_FILE : "包含文件"
    BDC_ARCHIVE ||--o{ BDC_OCR_TEMPLATE : "用于验证"
    BDC_ARCHIVE ||--o{ BDC_TEMPLATE_VALIDATION : "验证档案"
    BDC_ARCHIVE ||--o{ BDC_OCR_SUBTASK : "被处理"
    BDC_ARCHIVE ||--o{ BDC_OCR_RESULT : "产生结果"

    %% 档案类型关系
    BDC_ARCHIVE_TYPE ||--o{ BDC_ARCHIVE : "分类档案"
    BDC_ARCHIVE_TYPE ||--o{ BDC_DATA_SOURCE_SQL : "关联SQL"
    BDC_ARCHIVE_TYPE ||--o{ BDC_OCR_TEMPLATE : "定义模板"
    BDC_ARCHIVE_TYPE ||--o{ BDC_PROMPT_TEMPLATE : "提示词模板"

    %% 业务字段关系
    BDC_BUSINESS_FIELD ||--o{ BDC_TEMPLATE_FIELD : "被模板引用"

    %% OCR模板关系
    BDC_OCR_MODEL ||--o{ BDC_OCR_TEMPLATE : "配置模型"
    BDC_PROMPT_TEMPLATE ||--o{ BDC_OCR_TEMPLATE : "使用提示词"
    BDC_OCR_TEMPLATE ||--o{ BDC_TEMPLATE_VERSION : "包含版本"
    BDC_OCR_TEMPLATE ||--o{ BDC_TEMPLATE_VALIDATION : "验证记录"
    BDC_OCR_TEMPLATE ||--o{ BDC_OCR_TASK : "创建任务"

    %% 模板版本关系
    BDC_TEMPLATE_VERSION ||--o{ BDC_TEMPLATE_FIELD : "配置字段"
    BDC_TEMPLATE_VERSION ||--o{ BDC_OCR_TASK : "被任务使用"
    BDC_TEMPLATE_VERSION ||--o{ BDC_OCR_SUBTASK : "被子任务使用"
    BDC_TEMPLATE_VERSION ||--o{ BDC_OCR_RESULT : "产生结果"

    %% 模板字段关系
    BDC_TEMPLATE_FIELD ||--o{ BDC_OCR_RETURN_FIELD : "返回字段"

    %% OCR任务关系
    BDC_OCR_TASK ||--o{ BDC_OCR_SUBTASK : "包含子任务"
    BDC_OCR_SUBTASK ||--o{ BDC_OCR_RESULT : "产生结果"

    %% 用户操作关系
    BDC_USER ||--o{ BDC_OCR_TASK : "创建任务"
    BDC_USER ||--o{ BDC_OCR_TEMPLATE : "创建模板"
    BDC_USER ||--o{ BDC_TEMPLATE_VALIDATION : "执行验证"
    BDC_USER ||--o{ BDC_OCR_RESULT : "审核结果"
    BDC_USER ||--o{ BDC_FIELD_CONFLICT : "仲裁冲突"
    BDC_USER ||--o{ BDC_AUDIT_LOG : "产生日志"
```

---

## 二、按服务分组的 ERD

### 2.1 main-api 实体关系图

```mermaid
erDiagram
    BDC_DIVISION ||--o{ BDC_USER_DIVISION : "区县关联"
    BDC_USER ||--o{ BDC_USER_DIVISION : "多区县"
    BDC_ROLE ||--o{ BDC_ROLE_PERMISSION : "拥有"
    BDC_PERMISSION ||--o{ BDC_ROLE_PERMISSION : "被拥有"

    BDC_DIVISION ||--o{ BDC_BUSINESS_FIELD : "定义"
    BDC_DIVISION ||--o{ BDC_ARCHIVE_TYPE : "定义"
    BDC_DIVISION ||--o{ BDC_DATA_SOURCE : "配置"
    BDC_DATA_SOURCE ||--o{ BDC_DATA_SOURCE_SQL : "包含"

    BDC_DIVISION {
        BIGINT id PK
        VARCHAR division_code UK
        VARCHAR division_name
    }

    BDC_USER {
        BIGINT id PK
        VARCHAR username UK
        VARCHAR real_name
    }

    BDC_ROLE {
        BIGINT id PK
        VARCHAR role_code UK
        VARCHAR role_name
    }

    BDC_PERMISSION {
        BIGINT id PK
        VARCHAR perm_code UK
        VARCHAR resource_type
        VARCHAR action
    }

    BDC_USER_DIVISION {
        BIGINT id PK
        BIGINT user_id FK
        BIGINT division_id FK
        BIGINT role_id FK
    }

    BDC_ROLE_PERMISSION {
        BIGINT id PK
        BIGINT role_id FK
        BIGINT permission_id FK
    }

    BDC_BUSINESS_FIELD {
        BIGINT id PK
        VARCHAR field_code UK
        VARCHAR field_name
        VARCHAR field_type
        JSON enum_values
    }

    BDC_ARCHIVE_TYPE {
        BIGINT id PK
        VARCHAR type_code UK
        VARCHAR type_name
        JSON match_keywords
        INTEGER priority
    }

    BDC_DATA_SOURCE {
        BIGINT id PK
        VARCHAR name
        VARCHAR db_type
        VARCHAR host
    }

    BDC_DATA_SOURCE_SQL {
        BIGINT id PK
        BIGINT data_source_id FK
        VARCHAR source_type
        TEXT sql_template
    }
```

### 2.2 archive-api 实体关系图

```mermaid
erDiagram
    BDC_DATA_SOURCE ||--o{ BDC_ARCHIVE_BATCH : "来源"
    BDC_DATA_SOURCE_SQL ||--o{ BDC_ARCHIVE_BATCH : "定义"
    BDC_ARCHIVE_BATCH ||--o{ BDC_BUSINESS_SOURCE : "包含"
    BDC_ARCHIVE_BATCH ||--o{ BDC_ARCHIVE : "包含"
    BDC_BUSINESS_SOURCE ||--o{ BDC_ARCHIVE : "产生"
    BDC_ARCHIVE ||--o{ BDC_ARCHIVE_FILE : "包含"

    BDC_DIVISION ||--o{ BDC_ARCHIVE_BATCH : "创建"
    BDC_DIVISION ||--o{ BDC_ARCHIVE : "包含"
    BDC_DIVISION ||--o{ BDC_BUSINESS_SOURCE : "来源"

    BDC_ARCHIVE_BATCH {
        BIGINT id PK
        VARCHAR batch_no UK
        VARCHAR batch_name
        BIGINT data_source_id FK
        INTEGER total_count
        VARCHAR status
    }

    BDC_ARCHIVE {
        BIGINT id PK
        VARCHAR business_id
        VARCHAR archive_type
        BIGINT batch_id FK
        INTEGER page_count
        VARCHAR file_status
    }

    BDC_ARCHIVE_FILE {
        BIGINT id PK
        BIGINT archive_id FK
        VARCHAR file_uuid UK
        VARCHAR file_name
        INTEGER page_number
        BOOLEAN is_preprocessed
    }

    BDC_BUSINESS_SOURCE {
        BIGINT id PK
        BIGINT batch_id FK
        VARCHAR business_id
        VARCHAR datasource
        VARCHAR dyid
    }
```

### 2.3 ocr-api 实体关系图

```mermaid
erDiagram
    BDC_OCR_TEMPLATE ||--o{ BDC_TEMPLATE_VERSION : "包含"
    BDC_TEMPLATE_VERSION ||--o{ BDC_TEMPLATE_FIELD : "配置"
    BDC_TEMPLATE_FIELD ||--o{ BDC_OCR_RETURN_FIELD : "返回字段"
    BDC_TEMPLATE_VERSION ||--o{ BDC_OCR_TASK : "使用"
    BDC_OCR_TASK ||--o{ BDC_OCR_SUBTASK : "包含"
    BDC_OCR_SUBTASK ||--o{ BDC_OCR_RESULT : "产生"

    BDC_OCR_TEMPLATE ||--o{ BDC_TEMPLATE_VALIDATION : "验证"
    BDC_ARCHIVE ||--o{ BDC_TEMPLATE_VALIDATION : "用于"

    BDC_BUSINESS_SOURCE ||--o{ BDC_FIELD_CONFLICT : "冲突"

    BDC_OCR_TEMPLATE {
        BIGINT id PK
        VARCHAR template_name
        VARCHAR archive_type
        VARCHAR status
        JSON output_schema
        INTEGER current_version
    }

    BDC_TEMPLATE_VERSION {
        BIGINT id PK
        BIGINT template_id FK
        VARCHAR version_number
        INTEGER version
        JSON snapshot_data
        BOOLEAN is_active
    }

    BDC_TEMPLATE_FIELD {
        BIGINT id PK
        BIGINT version_id FK
        BIGINT business_field_id FK
        INTEGER field_priority
        INTEGER archive_type_priority
    }

    BDC_OCR_RETURN_FIELD {
        BIGINT id PK
        BIGINT template_field_id FK
        VARCHAR field_label
        VARCHAR json_key
        INTEGER priority
    }

    BDC_TEMPLATE_VALIDATION {
        BIGINT id PK
        BIGINT template_id FK
        BIGINT archive_id FK
        VARCHAR status
        VARCHAR satisfaction_rating
    }

    BDC_OCR_TASK {
        BIGINT id PK
        VARCHAR task_no UK
        BIGINT batch_id FK
        BIGINT template_version_id FK
        VARCHAR status
        NUMERIC progress
    }

    BDC_OCR_SUBTASK {
        BIGINT id PK
        BIGINT task_id FK
        VARCHAR subtask_no UK
        BIGINT archive_id FK
        VARCHAR status
    }

    BDC_OCR_RESULT {
        BIGINT id PK
        BIGINT subtask_id FK
        VARCHAR field_name
        TEXT field_value
        JSON field_bbox
        VARCHAR audit_status
    }

    BDC_FIELD_CONFLICT {
        BIGINT id PK
        VARCHAR business_id
        VARCHAR field_name
        JSON conflict_values
        TEXT selected_value
    }
```

---

## 三、核心业务流数据流

### 3.1 模板验证流程

```mermaid
erDiagram
    BDC_ARCHIVE ||--o{ BDC_TEMPLATE_VALIDATION : "选择档案"
    BDC_BUSINESS_FIELD ||--o{ BDC_TEMPLATE_FIELD : "配置业务字段"
    BDC_TEMPLATE_FIELD ||--o{ BDC_OCR_RETURN_FIELD : "配置OCR字段"
    BDC_OCR_MODEL ||--o{ BDC_TEMPLATE_VALIDATION : "选择模型"
    BDC_TEMPLATE_VALIDATION ||--o{ BDC_OCR_RESULT : "产生结果"

    BDC_TEMPLATE_VALIDATION {
        BIGINT id PK
        VARCHAR status "PENDING→PROCESSING→SUCCESS"
        JSON ocr_result_json "原始结果"
        JSON mapped_result_json "映射结果"
        VARCHAR satisfaction_rating "满意/基本/不满意"
    }
```

### 3.2 OCR 任务执行流程

```mermaid
erDiagram
    BDC_ARCHIVE_BATCH ||--o{ BDC_OCR_TASK : "批量任务"
    BDC_OCR_TEMPLATE ||--o{ BDC_OCR_TASK : "使用模板"
    BDC_TEMPLATE_VERSION ||--o{ BDC_OCR_TASK : "使用版本"
    BDC_OCR_TASK ||--o{ BDC_OCR_SUBTASK : "拆分"
    BDC_ARCHIVE ||--o{ BDC_OCR_SUBTASK : "处理档案"
    BDC_OCR_SUBTASK ||--o{ BDC_OCR_RESULT : "产生结果"

    BDC_OCR_TASK {
        VARCHAR task_no UK
        VARCHAR status "PENDING/PROCESSING/COMPLETED"
        NUMERIC progress "0-100"
    }

    BDC_OCR_SUBTASK {
        VARCHAR subtask_no UK
        VARCHAR status "PENDING/PROCESSING/COMPLETED/FAILED"
        INTEGER retry_count
        VARCHAR queue_name
    }
```

---

## 四、实体统计

| 服务 | 实体数量 | 颜色标记 |
|------|----------|----------|
| main-api | 15 | 🔵 蓝色 |
| archive-api | 4 | 🟡 黄色 |
| ocr-api | 11 | 🟢 绿色 |
| **合计** | **30** | - |

### 实体清单

**main-api (15)**:
- bdc_division, bdc_user, bdc_role, bdc_user_division
- bdc_permission, bdc_role_permission
- bdc_business_field, bdc_archive_type
- bdc_data_source, bdc_data_source_sql
- bdc_prompt_template, bdc_ocr_model
- bdc_interface_config, bdc_system_param, bdc_audit_log

**archive-api (4)**:
- bdc_archive_batch, bdc_archive, bdc_archive_file, bdc_business_source

**ocr-api (11)**:
- bdc_ocr_template, bdc_template_version, bdc_template_field, bdc_ocr_return_field
- bdc_template_validation
- bdc_ocr_task, bdc_ocr_subtask, bdc_ocr_task_his, bdc_ocr_subtask_his
- bdc_ocr_result, bdc_field_conflict

---

**文档版本**: 1.0
**创建时间**: 2026-03-22
**最后更新**: 2026-03-22
