# 数据治理模块 - 共享枚举定义

> **文档信息**
> - 版本: 1.0
> - 创建时间: 2026-03-22
> - 位置: `packages/shared/bdc_aiop_shared/enums.py`
> - 说明: 所有服务共享的枚举类型定义

---

## 使用说明

这些枚举定义用于：
- 数据库字段值约束
- API 请求/响应参数校验
- 前端下拉选项值
- 业务逻辑判断

**导入方式**:
```python
from bdc_aiop_shared.enums import (
    ArchiveTypeMatchLogic,
    OCRTemplateStatus,
    OCRTaskStatus,
    # ... 其他枚举
)
```

---

## 枚举定义

### 1. 档案类型匹配逻辑

```python
class ArchiveTypeMatchLogic(str, Enum):
    """档案类型匹配逻辑

    用于 bdc_archive_type.match_logic 字段
    决定档案名称如何匹配档案类型
    """
    ANY = "any"      # 匹配任意一个关键字
    ALL = "all"      # 匹配全部关键字
```

**使用示例**:
```python
# 买卖合同配置 ["合同", "契约", "补充协议"]，匹配逻辑 ANY
# 则 "房屋买卖合同"、"购房契约"、"补充协议" 都匹配为买卖合同
archive_type.match_logic = ArchiveTypeMatchLogic.ANY
```

---

### 2. OCR 模板状态

```python
class OCRTemplateStatus(str, Enum):
    """OCR 模板状态

    用于 bdc_ocr_template.status 字段
    """
    DRAFT = "draft"          # 草稿：仅自己可见，可继续编辑
    OFFICIAL = "official"    # 正式：所有人可见，可用于 OCR 任务
```

**使用示例**:
```python
if template.status == OCRTemplateStatus.OFFICIAL:
    # 正式模板可用于创建 OCR 任务
    allow_create_task = True
```

---

### 3. OCR 任务状态

```python
class OCRTaskStatus(str, Enum):
    """OCR 任务状态（主任务）

    用于 bdc_ocr_task.status 字段
    状态机: PENDING → PROCESSING → [PAUSED] → COMPLETED/FAILED/CANCELLED
    """
    PENDING = "pending"          # 待处理
    PROCESSING = "processing"    # 处理中
    PAUSED = "paused"            # 已暂停
    COMPLETED = "completed"      # 已完成
    FAILED = "failed"            # 处理失败
    CANCELLED = "cancelled"      # 已取消
    VOIDED = "voided"            # 已作废
```

**状态机**:
```
PENDING → PROCESSING → COMPLETED
              ↓
            PAUSED → PROCESSING
              ↓
            FAILED → (重试) → PENDING
              ↓
            CANCELLED
```

---

### 4. OCR 子任务状态

```python
class OCRSubtaskStatus(str, Enum):
    """OCR 子任务状态

    用于 bdc_ocr_subtask.status 字段
    子任务对应单个档案文件的处理
    """
    PENDING = "pending"          # 待处理
    PROCESSING = "processing"    # 处理中
    COMPLETED = "completed"      # 已完成
    FAILED = "failed"            # 处理失败
```

**说明**: 子任务状态比主任务简单，没有 PAUSED/CANCELLED/VOIDED 状态

---

### 5. 验证状态

```python
class ValidationStatus(str, Enum):
    """模板验证状态

    用于 bdc_template_validation.status 字段
    """
    PENDING = "pending"          # 待处理
    PROCESSING = "processing"    # 处理中
    SUCCESS = "success"          # 验证成功
    FAILED = "failed"            # 验证失败
```

---

### 6. 满意度评分

```python
class SatisfactionRating(str, Enum):
    """满意度评分

    用于 bdc_template_validation.satisfaction_rating 字段
    模板验证界面的满意度反馈
    """
    SATISFIED = "satisfied"       # 满意，可以直接使用
    NEUTRAL = "neutral"           # 基本满意，需要微调
    UNSATISFIED = "unsatisfied"   # 不满意，需要重新配置
```

**界面展示**:
- ⭐ 满意 - 可以直接使用
- ⭐ 基本满意 - 需要微调
- ⭐ 不满意 - 需要重新配置

---

### 7. 业务字段类型

```python
class BusinessFieldType(str, Enum):
    """业务字段类型

    用于 bdc_business_field.field_type 字段
    决定字段的数据类型和验证规则
    """
    TEXT = "text"         # 文本
    NUMBER = "number"     # 数字
    DATE = "date"         # 日期
    ENUM = "enum"         # 枚举
    BOOLEAN = "boolean"   # 布尔
```

**对应 JSON Schema 类型**:
| 字段类型 | JSON Schema 类型 | 示例 |
|----------|-----------------|------|
| TEXT | string | "北京市海淀区" |
| NUMBER | number | 5800000 |
| DATE | string (pattern) | "2024-01-10" |
| ENUM | string (enum) | "房改房（成本价）" |
| BOOLEAN | boolean | true/false |

---

### 8. 数据源类型

```python
class DataSourceType(str, Enum):
    """数据源类型（数据库类型）

    用于 bdc_data_source.db_type 字段
    """
    ORACLE = "oracle"
    SQL_SERVER = "sql_server"
    POSTGRESQL = "postgresql"
    MYSQL = "mysql"
```

---

### 9. 数据来源类型

```python
class SourceType(str, Enum):
    """数据来源类型（业务系统标识）

    用于 bdc_archive.datasource / bdc_archive_batch.source_type 字段
    """
    REGISTRATION_SYSTEM = "1100"   # 登记系统（不动产主数据源）
    DISTRICT_ARCHIVE = "2020"       # 区县档案（区县档案数据源）
    GOVERNANCE_DB = "1910"          # 治理库（数据治理数据源）
```

**说明**:
- 1100: 不动产登记主系统
- 2020: 各区县档案系统
- 1910: 数据治理平台

---

### 10. OCR 模型提供方

```python
class OCRModelProvider(str, Enum):
    """OCR 模型提供方

    用于 bdc_ocr_model.provider 字段
    """
    INTERNAL = "internal"    # 院内 OCR 模型（HTTP 接口）
    GLM_OCR = "glm-ocr"      # 智谱 GLM-OCR（通用识别）
    PADDLEOCR = "paddleocr"  # PaddleOCR（表格/票据识别）
    ALIYUN = "aliyun"        # 阿里云 OCR
    CEYUAN = "ceyuan"        # 测绘院大模型（高精度识别）
    CUSTOM = "custom"        # 自定义模型（配置 URL）
```

---

### 11. 模板变更类型

```python
class ChangeType(str, Enum):
    """模板版本变更类型

    用于 bdc_template_version.change_type 字段
    遵循语义化版本控制规范
    """
    MAJOR = "major"    # 破坏性变更：字段增删
    MINOR = "minor"    # 功能变更：配置调整、提示词修改
    PATCH = "patch"    # 修复性修改：参数微调
```

**版本号规则**:
- MAJOR: 字段增删 → 版本号 +1.0.0
- MINOR: 配置调整 → 版本号 +0.1.0
- PATCH: 修复修改 → 版本号 +0.0.1

---

### 12. 冲突选择原因

```python
class ConflictSelectReason(str, Enum):
    """字段冲突选择原因

    用于 bdc_field_conflict.select_reason 字段
    记录冲突解决的决策依据
    """
    PRIORITY = "priority"       # 按优先级自动选择
    CONFIDENCE = "confidence"   # 按置信度选择
    MANUAL = "manual"           # 人工选择
```

**使用场景**:
- 同一业务下多份档案对同一字段有识别结果时
- 系统按优先级/置信度自动选择
- 或人工覆盖选择

---

### 13. 档案文件状态

```python
class ArchiveFileStatus(str, Enum):
    """档案文件预处理状态

    用于 bdc_archive.file_status 字段
    """
    PENDING = "pending"          # 待处理
    PROCESSING = "processing"    # 预处理中
    COMPLETED = "completed"      # 已完成
    FAILED = "failed"            # 处理失败
```

---

### 14. 接口类型

```python
class InterfaceType(str, Enum):
    """接口配置类型

    用于 bdc_interface_config.interface_type 字段
    """
    OCR = "ocr"           # OCR 识别接口
    ARCHIVE = "archive"   # 档案获取接口
    STORAGE = "storage"   # 存储接口
```

---

### 15. 提示词模板类型

```python
class PromptTemplateType(str, Enum):
    """提示词模板类型

    用于 bdc_prompt_template.template_type 字段
    """
    SYSTEM = "system"    # 系统提示词（给 AI 的指令）
    USER = "user"        # 用户提示词（任务描述）
```

---

## 完整代码

```python
"""BDC-AIOP 共享枚举定义

此模块包含所有服务共享的枚举类型。
用于数据库字段约束、API 参数校验、业务逻辑判断。

导入示例:
    >>> from bdc_aiop_shared.enums import OCRTaskStatus, BusinessFieldType
    >>> status = OCRTaskStatus.PROCESSING
    >>> field_type = BusinessFieldType.DATE
"""

from enum import Enum


class ArchiveTypeMatchLogic(str, Enum):
    """档案类型匹配逻辑

    用于 bdc_archive_type.match_logic 字段
    """
    ANY = "any"      # 匹配任意一个关键字
    ALL = "all"      # 匹配全部关键字


class OCRTemplateStatus(str, Enum):
    """OCR 模板状态"""
    DRAFT = "draft"
    OFFICIAL = "official"


class OCRTaskStatus(str, Enum):
    """OCR 任务状态（主任务）"""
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
    """模板验证状态"""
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
    """数据源类型（数据库类型）"""
    ORACLE = "oracle"
    SQL_SERVER = "sql_server"
    POSTGRESQL = "postgresql"
    MYSQL = "mysql"


class SourceType(str, Enum):
    """数据来源类型（业务系统标识）"""
    REGISTRATION_SYSTEM = "1100"
    DISTRICT_ARCHIVE = "2020"
    GOVERNANCE_DB = "1910"


class OCRModelProvider(str, Enum):
    """OCR 模型提供方"""
    INTERNAL = "internal"
    GLM_OCR = "glm-ocr"
    PADDLEOCR = "paddleocr"
    ALIYUN = "aliyun"
    CEYUAN = "ceyuan"
    CUSTOM = "custom"


class ChangeType(str, Enum):
    """模板版本变更类型"""
    MAJOR = "major"
    MINOR = "minor"
    PATCH = "patch"


class ConflictSelectReason(str, Enum):
    """字段冲突选择原因"""
    PRIORITY = "priority"
    CONFIDENCE = "confidence"
    MANUAL = "manual"


class ArchiveFileStatus(str, Enum):
    """档案文件预处理状态"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class InterfaceType(str, Enum):
    """接口配置类型"""
    OCR = "ocr"
    ARCHIVE = "archive"
    STORAGE = "storage"


class PromptTemplateType(str, Enum):
    """提示词模板类型"""
    SYSTEM = "system"
    USER = "user"


# 导出所有枚举
__all__ = [
    "ArchiveTypeMatchLogic",
    "OCRTemplateStatus",
    "OCRTaskStatus",
    "OCRSubtaskStatus",
    "ValidationStatus",
    "SatisfactionRating",
    "BusinessFieldType",
    "DataSourceType",
    "SourceType",
    "OCRModelProvider",
    "ChangeType",
    "ConflictSelectReason",
    "ArchiveFileStatus",
    "InterfaceType",
    "PromptTemplateType",
]
```

---

## 枚举使用速查表

| 枚举名 | 用途表 | 用途字段 |
|--------|--------|----------|
| ArchiveTypeMatchLogic | bdc_archive_type | match_logic |
| OCRTemplateStatus | bdc_ocr_template | status |
| OCRTaskStatus | bdc_ocr_task | status |
| OCRSubtaskStatus | bdc_ocr_subtask | status |
| ValidationStatus | bdc_template_validation | status |
| SatisfactionRating | bdc_template_validation | satisfaction_rating |
| BusinessFieldType | bdc_business_field | field_type |
| DataSourceType | bdc_data_source | db_type |
| SourceType | bdc_archive, bdc_archive_batch | datasource, source_type |
| OCRModelProvider | bdc_ocr_model | provider |
| ChangeType | bdc_template_version | change_type |
| ConflictSelectReason | bdc_field_conflict | select_reason |
| ArchiveFileStatus | bdc_archive | file_status |
| InterfaceType | bdc_interface_config | interface_type |
| PromptTemplateType | bdc_prompt_template | template_type |

---

**文档版本**: 1.0
**创建时间**: 2026-03-22
**最后更新**: 2026-03-22
