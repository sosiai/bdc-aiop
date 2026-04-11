# 字段映射引擎设计

## 文档信息

| 项 | 内容 |
|---|---|
| **版本** | 1.0 |
| **创建时间** | 2026-03-18 |

---

## 1. 概述

字段映射引擎负责将 OCR 返回的原始字段映射到业务字段，支持优先级配置和多层映射逻辑。

---

## 2. 核心算法

### 2.1 字段映射

```python
def map_ocr_fields_to_business(ocr_result, field_mappings):
    """
    将 OCR 返回字段映射到业务字段（按优先级）

    Args:
        ocr_result: OCR 直接返回的 JSON 结果
        field_mappings: 字段映射配置（含关键字优先级）

    Returns:
        映射后的业务字段值
    """
    result = {}

    for mapping in field_mappings:
        business_field = mapping["business_field"]
        ocr_fields = sorted(mapping["ocr_fields"], key=lambda x: x["priority"])

        # 按优先级依次尝试，取第一个有值的
        mapped_value = None
        mapped_source = None

        for ocr_field in ocr_fields:
            json_key = ocr_field["json_key"]
            if json_key in ocr_result:
                value = ocr_result[json_key]
                if value and str(value).strip():
                    mapped_value = value
                    mapped_source = json_key
                    break

        result[business_field] = {
            "value": mapped_value or "",
            "source": mapped_source,
            "priority": ocr_fields[0]["priority"] if ocr_fields else None
        }

    return result
```

### 2.2 档案类型匹配

```python
def match_archive_type(archive_name, archive_types):
    """
    根据档案名称匹配档案类型

    Args:
        archive_name: 档案名称
        archive_types: 档案类型列表（含 match_keywords 和 match_logic）

    Returns:
        匹配的档案类型，未匹配返回 None
    """
    for archive_type in archive_types:
        if not archive_type['is_active']:
            continue

        keywords = archive_type.get('match_keywords', [])
        match_logic = archive_type.get('match_logic', 'any')

        if match_logic == 'any':
            for keyword in keywords:
                if keyword in archive_name:
                    return archive_type
        else:
            if all(keyword in archive_name for keyword in keywords):
                return archive_type

    return None
```

---

## 3. 枚举类型处理

### 3.1 枚举验证

```python
def validate_enum_field(field_value, enum_values):
    """
    验证枚举类型字段值

    Args:
        field_value: 字段值
        enum_values: 枚举值列表

    Returns:
        bool: 是否有效
    """
    return field_value in enum_values
```

### 3.2 枚举值映射

```python
def map_to_enum_value(ocr_value, enum_mapping):
    """
    将 OCR 返回值映射到枚举值

    Args:
        ocr_value: OCR 返回的原始值
        enum_mapping: 枚举值映射表

    Returns:
        映射后的枚举值
    """
    for ocr_key, enum_value in enum_mapping.items():
        if ocr_key in str(ocr_value):
            return enum_value
    return None
```

---

## 4. 两层优先级

### 4.1 优先级层级

1. **关键字优先级**（字段内优先级）
   - 同一业务字段可配置多个 OCR 返回字段
   - 按 priority 字段排序，数字越小优先级越高

2. **档案类型优先级**（字段间优先级）
   - 不同档案类型的可信度不同
   - 高优先级档案的数据优先采用

### 4.2 协同工作流程

```
1. 先按档案类型优先级选择档案来源
2. 再在选中的档案内按关键字优先级选择字段值
```

---

## 5. 冲突解决

### 5.1 冲突场景

| 场景 | 处理方式 |
|------|----------|
| 同一档案内多字段识别结果冲突 | 按关键字优先级自动选择 |
| 不同档案类型识别结果冲突 | 按档案类型优先级自动选择 |
| 优先级相同时置信度不同 | 按置信度取高者 |
| 需人工覆盖 | 标记「人工修正」，优先级高于自动结果 |

### 5.2 冲突记录

```python
def record_conflict(business_id, field_name, conflict_values, selected_value):
    """
    记录字段冲突

    Args:
        business_id: 业务 ID
        field_name: 字段名称
        conflict_values: 冲突值列表
        selected_value: 选中的值
    """
    conflict_record = {
        "business_id": business_id,
        "field_name": field_name,
        "conflict_values": conflict_values,
        "selected_value": selected_value,
        "created_at": datetime.now().isoformat()
    }
    # 存储到 bdc_field_conflict 表
```

---

## 6. 相关文档

| 文档 | 路径 |
|------|------|
| 字段映射逻辑 | `docs/04-data-model/field-mapping-logic.md` |
| 数据模型设计 | `docs/04-data-model/erd.md` |

---

**文档版本**: 1.0
**创建时间**: 2026-03-18
