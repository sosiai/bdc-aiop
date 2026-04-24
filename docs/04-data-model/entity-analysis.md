# OCR模板验证界面 - 数据模型分析

**分析日期**: 2026-03-22
**分析范围**: 需求文档 + 界面设计 + 前端代码
**目的**: 提取数据实体，对比需求与界面，按服务分组

---

## 第一部分：从需求文档提取的数据实体

### 1.1 核心实体清单（来自 SRS）

| 序号 | 实体名称 | 主要来源 | 关键属性 |
|------|----------|----------|----------|
| 1 | **OCR模板** (OCR Template) | SRS 3.3.1 | 模板名称、档案类型标识、参考图片UUID、自定义提示词、状态（草稿/正式）、版本记录 |
| 2 | **档案文件** (Archive) | SRS 3.2 | 业务ID、档案类型、批次、页数、文件UUID、处理状态 |
| 3 | **档案批次** (Archive Batch) | SRS 3.2.1 | 批次名称、创建条件、状态（待处理/处理中/已完成） |
| 4 | **业务字段** (Business Field) | SRS 3.4.1 | 32个关键字段（登记时间、交易价格等）、字段编码、数据类型、验证规则 |
| 5 | **OCR任务** (OCR Task) | SRS 3.5 | 主任务、子任务、状态、页数拆分、处理进度 |
| 6 | **OCR结果** (OCR Result) | SRS 3.5.3 | 字段bbox、识别值、置信度、状态 |
| 7 | **档案类型** (Archive Type) | SRS 3.3 + confirmed-issues | 类型名称、标识、模糊匹配关键字、匹配逻辑(any/all) |
| 8 | **数据源配置** (Data Source) | SRS 3.1.2 | 数据库类型(Oracle/SQL Server/PostgreSQL/MySQL)、SQL模板、公用/自定义 |
| 9 | **提示词模板** (Prompt Template) | SRS 3.3.1 | 系统提示词、用户自定义提示词、档案类型关联 |
| 10 | **用户** (User) | SRS 3.1.1 | 角色（超级/市级/区县管理员/普通用户）、区县关联 |
| 11 | **人工校验记录** (Manual Verification) | SRS 3.5.4 | 校验触发条件、抽样比例、置信度阈值 |
| 12 | **统计数据** (Statistics) | SRS 3.6 | 业务级/档案级完成率、识别成功率、处理速度 |

### 1.2 来自 confirmed-issues-summary.md 的关键补充

| 实体 | 补充字段 | 说明 |
|------|----------|------|
| **bdc_data_source_sql** | sql_template | 可配置SQL，支持不同区县不同配置 |
| **bdc_business_field** | is_public, division_id | 字段支持区县级别私有配置 |
| **bdc_archive_type** | match_keywords, match_logic, priority | 模糊匹配档案名称关键字 + 档案类型优先级 |
| **bdc_ocr_result** | field_bbox | JSON字段预留bbox坐标 |
| **模板与档案类别关系** | 隐式关联 | 通过档案选择自动确定，保存时无需再选 |
| **字段优先级** | field_priority (关键字优先级) | 同一档案内多字段优先级 |
| **档案类型优先级** | archive_type_priority | 不同档案类型的可信度优先级 |

### 1.3 需求文档中的字段映射逻辑

```
业务字段：登记时间
├─ OCR 字段 1: 申请日期 (priority=1, json_key=application_date)
├─ OCR 字段 2: 受理时间 (priority=2, json_key=acceptance_time)
└─ OCR 字段 3: 审核日期 (priority=3, json_key=audit_date)

取值逻辑：按优先级依次尝试，取第一个有值的
```

---

## 第二部分：从界面设计提取的字段

### 2.1 模块 1：档案选择（界面字段）

**表单/搜索字段**:
- 选择方式切换（单选按钮）：选择已有档案 / 上传新档案
- 档案批次（下拉选择）
- 档案类别（下拉选择）
- 业务号（文本输入框，支持模糊搜索）
- 档案列表（表格）：业务号、页数、单选操作
- 分页控件：上一页/下一页、页码显示

**上传字段**:
- 拖拽上传区域
- 文件类型限制：JPG, PNG, PDF
- 文件大小限制：最大 20MB
- 档案类别（上传时必填）

### 2.2 模块 2：字段设置（界面字段）

**业务字段选择**:
- 下拉多选框（支持搜索过滤）
- 已选字段标签（可删除）

**OCR字段配置（每个业务字段的卡片）**:
- 字段标签（中文）
- JSON Key（拼音/英文，自动生成但可编辑）
- 优先级（数字，可拖拽排序）
- 赋值逻辑显示（如"申请日期 > 受理时间 > 审核日期"）
- JSON Schema 预览（自动生成）

**枚举字段额外字段**:
- 枚举值列表显示
- OCR返回字段到枚举值的映射配置

### 2.3 模块 3：模型设置（界面字段）

**模型选择**:
- OCR模型（下拉）：内部模型、本地多模态模型、自定义模型

**提示词配置**:
- 系统提示词（多行文本）
- 模板库按钮（打开弹窗）
- 历史记录按钮
- 用户提示词（多行文本，自动生成，最大5000字）
- 字数统计显示（如"125/5000"）

### 2.4 模块 4：处理结果（界面字段）

**执行控制**:
- 执行提取按钮
- 处理状态显示

**进度显示**:
- 进度条
- 进度百分比
- 当前步骤说明（如"正在理解档案结构..."）
- 预计剩余时间

**结果展示**:
- 视图切换（表单视图 / 原始JSON）
- 表单视图字段：业务字段、提取字段、识别值、状态
- JSON视图：代码高亮显示
- 满意度验证：单选（满意/基本满意/不满意）、修改意见输入框

### 2.5 模块 5：保存模板（界面字段）

**模板信息**:
- 模板名称（必填）
- 档案类别（通过档案选择隐式确定）
- 模板状态（单选）：草稿 / 正式
- 变更说明（文本域）
- 配置摘要（自动统计）：字段数量、档案类型等

**保存操作**:
- 保存模板按钮
- 保存并测试按钮

### 2.6 右侧预览区域（界面字段）

**原图预览（上）**:
- 图片/PDF预览区域
- 分页导航（PDF多页）
- 工具栏：放大(125%/150%/200%)、缩小(75%/50%/25%)、旋转(90度)、原图/标注切换、上一页/下一页
- PDF缩略图导航

**标注显示**:
- 红色框选（识别字段位置）
- 字段标签（显示字段名称和置信度）
- 点击标注高亮对应结果字段

**提取结果（下）**:
- 表单视图/原始JSON切换
- 结果展示区域

---

## 第三部分：需求 vs 界面 对照分析

### 3.1 需求有但界面未体现的字段

| 序号 | 需求字段 | 来源 | 说明 | 解决方案 |
|------|----------|------|------|----------|
| 1 | **模板版本管理** | SRS 3.3.1 | 需求要求"保存档案OCR模板信息的变更记录和版本"，界面仅显示当前配置，无版本历史 | 新增 `bdc_template_version` 表 |
| 2 | **数据源配置** | SRS 3.1.2 | 需求有完整的数据源管理（Oracle/SQL Server等），界面直接查询档案，未体现数据源选择 | 已在 main-api 实现 |
| 3 | **用户角色/权限** | SRS 3.1.1 | 需求区分超级/市级/区县管理员，界面未体现权限控制相关字段 | 已在 main-api 实现 |
| 4 | **档案来源标识** | SRS 3.2.1 | 1100类/2020类/1910类数据来源标识，界面未体现 | 已在 `bdc_archive.datasource` 字段 |
| 5 | **预处理参数** | SRS 3.2.2 | 图片裁剪、压缩、DPI等参数配置，界面直接显示已预处理档案 | 已在 `bdc_archive_file.preprocess_params` 字段 |
| 6 | **OCR模型详细配置** | SRS 3.1.3 | URL、请求头、认证方式等，界面仅选择模型名称 | 已在 `bdc_ocr_model` 表 |
| 7 | **档案类型优先级** | confirmed-issues #7 | 需求有两层优先级，界面只体现关键字优先级，未体现档案类型优先级 | 新增界面配置 + `bdc_template_field.archive_type_priority` 字段 |
| 8 | **人工校验配置** | SRS 3.5.4 | 全量/抽样/失败必校验等触发条件配置，界面未体现 | 后续版本实现 |
| 9 | **统计数据展示** | SRS 3.6 | 各种成功率、处理速度统计，界面仅显示单任务进度 | 后续版本实现 |

### 3.2 界面有但需求未明确提到的字段

| 序号 | 界面字段 | 模块 | 说明 | 数据模型对应 |
|------|----------|------|------|--------------|
| 1 | **JSON Schema实时预览** | 字段设置 | 界面显示实时生成的JSON Schema，需求只提到JSON Key | `bdc_ocr_template.output_schema` |
| 2 | **图片缩放比例** | 原图预览 | 125%/150%/200%等具体比例，需求只说"缩放" | 前端控制，默认100% |
| 3 | **字数统计显示** | 模型设置 | "125/5000"格式，需求只说"最大5000字" | 前端控制，最大5000字符 |
| 4 | **配置摘要统计** | 保存模板 | 自动统计字段数量，需求有"变更记录"但未明确此统计 | 前端计算展示 |
| 5 | **赋值逻辑可视化** | 字段设置 | 如"申请日期 > 受理时间 > 审核日期"，需求描述在逻辑里 | 前端根据优先级生成 |
| 6 | **满意度反馈** | 处理结果 | 满意/基本满意/不满意+意见，需求在"人工校验"章节但未在模板验证界面明确 | 新增 `bdc_template_validation` 表 |
| 7 | **拖拽上传** | 档案选择 | 需求只说"上传"，界面有拖拽区域 | archive-api 实现 |
| 8 | **PDF缩略图导航** | 原图预览 | 需求说"分页"，界面有缩略图 | 前端根据 `bdc_archive_file` 列表生成 |
| 9 | **预计剩余时间** | 处理结果 | 需求只说"进度"，界面有预计时间 | 前端根据处理速度估算 |
| 10 | **提示词模板库弹窗** | 模型设置 | 需求有"系统提示词"，界面的模板库是增强功能 | `bdc_prompt_template` 表 |

### 3.3 命名差异对照

| 需求命名 | 界面/代码命名 | 数据库字段 | 说明 |
|----------|---------------|------------|------|
| OCR返回字段 | OCR字段 / ocrFields | `bdc_ocr_return_field` | 已统一 |
| 关键字优先级 | priority | `field_priority` + `priority` | 两层优先级 |
| 档案类型 | Archive Type / 档案类别 | `archive_type` | 已统一 |
| 提示词 | Prompt / 提示词 | `system_prompt` / `user_prompt` | 已统一 |
| 变更说明 | 未明确 | `change_summary` / `change_reason` | 已补充 |
| field_bbox | bbox | `field_bbox` | 格式：JSON {x, y, width, height, page} |
| 模板状态（草稿/正式） | status | `status` (draft/official) | 已统一 |

---

## 第四部分：按服务归属分组实体

### 4.1 main-api 负责的实体（平台层）

**用户与权限**:
| 表名 | 说明 | 核心字段 |
|------|------|----------|
| `bdc_division` | 区县表 | division_code, division_name, level |
| `bdc_user` | 用户表 | username, real_name, is_active |
| `bdc_role` | 角色表 | role_code, role_name, is_system |
| `bdc_user_division` | 用户-区县关联表 | user_id, division_id, is_primary |
| `bdc_permission` | 权限表 | perm_code, resource_type, action |
| `bdc_role_permission` | 角色-权限关联表 | role_id, permission_id |

**业务配置**:
| 表名 | 说明 | 核心字段 |
|------|------|----------|
| `bdc_business_field` | 业务字段表 | field_code, field_name, field_type, enum_values, is_public |
| `bdc_archive_type` | 档案类型表 | type_code, match_keywords, match_logic, priority |
| `bdc_data_source` | 数据源配置表 | db_type, host, port, password_enc |
| `bdc_data_source_sql` | SQL模板表 | source_type, sql_template |
| `bdc_prompt_template` | 提示词模板表 | template_type, content, archive_type |
| `bdc_ocr_model` | OCR模型配置表 | provider, endpoint_url, auth_config |
| `bdc_interface_config` | 接口配置表 | interface_type, endpoint_url, timeout_seconds |
| `bdc_system_param` | 系统参数表 | param_key, param_value |
| `bdc_audit_log` | 操作日志表 | operation, resource_type, request_params |

### 4.2 archive-api 负责的实体（档案服务）

| 表名 | 说明 | 核心字段 |
|------|------|----------|
| `bdc_archive_batch` | 档案批次表 | batch_no, data_source_sql_id, query_conditions |
| `bdc_archive` | 档案表 | business_id, archive_type, batch_id, page_count, file_status |
| `bdc_archive_file` | 档案文件表 | file_uuid, file_name, page_number, is_preprocessed |
| `bdc_business_source` | 业务来源表 | business_id, datasource(1100/2020/1910), dyid |

### 4.3 ocr-api 负责的实体（OCR服务）

**模板管理**:
| 表名 | 说明 | 核心字段 |
|------|------|----------|
| `bdc_ocr_template` | OCR模板主表 | template_name, archive_type, status, output_schema |
| `bdc_template_version` | 模板版本表 | version, change_type, snapshot_data, is_active |
| `bdc_template_field` | 模板字段配置表 | business_field_id, field_priority, archive_type_priority |
| `bdc_ocr_return_field` | OCR返回字段表 | field_label, json_key, priority |
| `bdc_template_validation` | 模板验证记录表 | satisfaction_rating, satisfaction_feedback, mapped_result_json |

**任务管理**:
| 表名 | 说明 | 核心字段 |
|------|------|----------|
| `bdc_ocr_task` | OCR主任务表 | task_type, status, progress, total_count |
| `bdc_ocr_subtask` | OCR子任务表 | file_uuids, retry_count, queue_name, processing_time |
| `bdc_ocr_task_his` | OCR历史主任务表 | archived_at |
| `bdc_ocr_subtask_his` | OCR历史子任务表 | archived_at |

**结果管理**:
| 表名 | 说明 | 核心字段 |
|------|------|----------|
| `bdc_ocr_result` | OCR结果表 | field_value, field_bbox, audit_status, is_synced |
| `bdc_field_conflict` | 字段冲突记录表 | conflict_values, selected_value, select_reason |

### 4.4 packages/shared 需要共享的枚举

```python
from enum import Enum

class ArchiveTypeMatchLogic(str, Enum):
    """档案类型匹配逻辑"""
    ANY = "any"
    ALL = "all"

class OCRTemplateStatus(str, Enum):
    """OCR模板状态"""
    DRAFT = "draft"
    OFFICIAL = "official"

class OCRTaskStatus(str, Enum):
    """OCR任务状态"""
    PENDING = "pending"
    PROCESSING = "processing"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    VOIDED = "voided"

class OCRSubtaskStatus(str, Enum):
    """OCR子任务状态"""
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
    """OCR模型提供方"""
    INTERNAL = "internal"
    GLM_OCR = "glm-ocr"
    PADDLEOCR = "paddleocr"
    ALIYUN = "aliyun"
    CEYUAN = "ceyuan"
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

## 第五部分：关键问题与解决方案

### 5.1 已确认的设计问题

| 问题 | 解决方案 | 状态 |
|------|----------|------|
| 模板版本管理 | 新增 `bdc_template_version` 表，支持版本回滚、列表查询、编辑查看 | 已确认 |
| 档案类型优先级 | 新增 `bdc_archive_type.priority` + `bdc_template_field.archive_type_priority`，界面增加优先级配置图标 | 已确认 |
| BBox坐标系统 | 采用**相对坐标(0-1)**，格式 `{"x": 0.15, "y": 0.25, "width": 0.30, "height": 0.10, "page": 1}` | 已确认 |
| 表主键类型 | 所有业务表与配置表主键统一使用 BIGINT 自增，禁止使用 UUID 作为主键 | 已确认 |
| 满意度数据 | 新增 `bdc_template_validation` 表存储 | 已确认 |

### 5.2 BBox坐标系统详细设计

**存储格式**（相对坐标）：
```json
{
  "x": 0.15,
  "y": 0.25,
  "width": 0.30,
  "height": 0.10,
  "page": 1
}
```

**转换为绝对像素**（前端渲染）：
```javascript
absoluteX = bbox.x * imageWidth
absoluteY = bbox.y * imageHeight
absoluteWidth = bbox.width * imageWidth
absoluteHeight = bbox.height * imageHeight
```

**标注样式**：
- 边框颜色：红色（#FF0000）
- 边框宽度：2px
- 字体大小：12px
- 字体颜色：红色（#FF0000）
- 背景：半透明白色（rgba(255,255,255,0.8)）

### 5.3 两层优先级协同工作流程

```
1. 先按档案类型优先级选择档案来源
   → bdc_archive_type.priority
   → bdc_template_field.archive_type_priority

2. 再在选中的档案内按关键字优先级选择字段值
   → bdc_ocr_return_field.priority
```

---

## 附录：完整实体关系图

```
[main-api]
├── bdc_division (区县)
├── bdc_user (用户)
├── bdc_role (角色)
├── bdc_permission (权限)
├── bdc_user_division (用户-区县关联)
├── bdc_role_permission (角色-权限关联)
├── bdc_business_field (业务字段)
├── bdc_archive_type (档案类型) ← match_keywords, match_logic, priority
├── bdc_data_source (数据源) ← bdc_data_source_sql
├── bdc_prompt_template (提示词模板)
├── bdc_ocr_model (OCR模型)
├── bdc_interface_config (接口配置)
├── bdc_system_param (系统参数)
└── bdc_audit_log (操作日志)

[archive-api]
├── bdc_archive_batch (档案批次) ← bdc_data_source
├── bdc_archive (档案) ← bdc_archive_type, bdc_archive_batch
│   └── bdc_archive_file (档案文件页)
└── bdc_business_source (业务来源)

[ocr-api]
├── bdc_ocr_template (OCR模板) ← bdc_archive_type, bdc_ocr_model
│   └── bdc_template_version (版本)
│       └── bdc_template_field (字段配置) ← bdc_business_field
│           └── bdc_ocr_return_field (返回字段优先级)
├── bdc_template_validation (验证记录) ← bdc_archive, satisfaction_rating
├── bdc_ocr_task (主任务) ← bdc_archive_batch, bdc_ocr_template
│   └── bdc_ocr_subtask (子任务) ← bdc_archive
│       └── bdc_ocr_result (结果)
├── bdc_ocr_task_his (历史主任务)
├── bdc_ocr_subtask_his (历史子任务)
└── bdc_field_conflict (字段冲突)
```

---

## 实体统计

| 服务 | 实体数量 |
|------|----------|
| main-api | 15 |
| archive-api | 4 |
| ocr-api | 11 |
| **合计** | **30** |

---

**文档版本**: 2.0
**创建时间**: 2026-03-22
**最后更新**: 2026-03-22
