# 字段映射逻辑

## 文档信息

| 项 | 内容 |
|---|---|
| **版本** | 1.0 |
| **创建时间** | 2026-03-17 |

---

## 1. 字段映射与优先级逻辑

### 1.1 核心算法

```python
def map_ocr_fields_to_business(ocr_result, field_mappings):
    """
    将 OCR 返回字段映射到业务字段（按优先级）

    Args:
        ocr_result: OCR 直接返回的 JSON 结果
            {
                "application_date": "2024-01-10",
                "acceptance_time": "",
                "audit_date": ""
            }

        field_mappings: 字段映射配置
            [
                {
                    "business_field": "登记时间",
                    "ocr_fields": [
                        {"json_key": "application_date", "priority": 1},
                        {"json_key": "acceptance_time", "priority": 2},
                        {"json_key": "audit_date", "priority": 3}
                    ]
                }
            ]

    Returns:
        {
            "登记时间": {
                "value": "2024-01-10",
                "source": "application_date",
                "priority": 1
            }
        }
    """

    result = {}

    # 处理字段映射（优先级逻辑）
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
                if value and str(value).strip():  # 值不为空
                    mapped_value = value
                    mapped_source = json_key
                    break

        # 保存映射结果
        result[business_field] = {
            "value": mapped_value or "",
            "source": mapped_source,
            "priority": ocr_fields[0]["priority"] if ocr_fields else None
        }

    return result
```

### 1.2 映射逻辑图示

```
业务字段：登记时间
├─ OCR 返回字段 1: 申请日期 (priority=1, json_key=application_date)
├─ OCR 返回字段 2: 受理时间 (priority=2, json_key=acceptance_time)
└─ OCR 返回字段 3: 审核日期 (priority=3, json_key=audit_date)

取值逻辑：按优先级依次尝试，取第一个有值的
```

---

## 2. 档案类型关键字匹配

### 2.1 匹配算法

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
            # 匹配任意一个关键字
            for keyword in keywords:
                if keyword in archive_name:
                    return archive_type
        else:
            # 匹配全部关键字
            if all(keyword in archive_name for keyword in keywords):
                return archive_type

    return None
```

### 2.2 匹配示例

```python
# 档案类型配置
archive_types = [
    {
        "type_code": "MAINTENANCE_CONTRACT",
        "type_name": "买卖合同",
        "match_keywords": ["合同", "契约", "补充协议"],
        "match_logic": "any"
    }
]

# 匹配示例
match_archive_type("北京市房屋买卖合同", archive_types)  # → 买卖合同
match_archive_type("购房契约", archive_types)             # → 买卖合同
match_archive_type("补充协议", archive_types)            # → 买卖合同
```

---

## 3. 枚举类型字段处理

### 3.1 枚举验证算法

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

# 示例：房屋性质枚举验证
enum_values = [
    "房改房（成本价）",
    "房改房（优惠价）",
    "房改房（标准价）",
    "按经济适用住房管理",
    "经济适用住房"
]

# 验证
is_valid = validate_enum_field("房改房（成本价）", enum_values)  # True
```

### 3.2 枚举类型字段 JSON Schema 示例

```json
{
  "name": "SchemaModel",
  "strict": true,
  "schema": {
    "type": "object",
    "properties": {
      "房屋性质": {
        "type": "string",
        "description": "结合盖章内容选择房屋性质；按 xx 价出售，请选择"房改房（xx 价）"，经济适用住房和按经济适用住房管理是两张类型，不要混淆；",
        "enum": [
          "房改房（成本价）",
          "房改房（优惠价）",
          "房改房（标准价）",
          "按经济适用住房管理",
          "经济适用住房"
        ]
      }
    },
    "required": ["房屋性质"],
    "additionalProperties": false
  }
}
```

---

## 4. 两层优先级协同

### 4.1 优先级层级

1. **关键字优先级**（字段内优先级）
   - 同一业务字段可配置多个 OCR 返回字段
   - 按 priority 字段排序，数字越小优先级越高
   - 赋值逻辑：按优先级依次尝试，取第一个有值的字段

2. **档案类型优先级**（字段间优先级）
   - 不同档案类型的可信度和重要程度不同
   - 当同一业务下多份档案对同一字段有识别结果时，优先采用高优先级档案的数据

### 4.2 协同工作流程

```
1. 先按档案类型优先级选择档案来源
2. 再在选中的档案内按关键字优先级选择字段值
```

### 4.3 冲突解决策略

| 场景 | 处理方式 |
|------|----------|
| 同一档案内多字段识别结果冲突 | 按关键字优先级自动选择 |
| 不同档案类型识别结果冲突 | 按档案类型优先级自动选择 |
| 优先级相同时置信度不同 | 按置信度取高者 |
| 需人工覆盖 | 标记「人工修正」，优先级高于自动结果 |

---

**文档版本**: 1.0
**创建时间**: 2026-03-17
