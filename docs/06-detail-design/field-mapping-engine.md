# 字段映射引擎设计

## 文档信息

| 项 | 内容 |
|---|---|
| **版本** | 2.0 |
| **创建时间** | 2026-03-18 |
| **更新时间** | 2026-04-21 |

---

## 1. 概述

字段映射引擎负责将 OCR 返回的原始 JSON 解析为结构化字段，并支持优先级合并到业务字段。

### 1.1 数据处理流程

```
OCR JSON → 字段解析 → bdc_ocr_result_fields → 优先级合并 → bdc_ocr_result_union
```

### 1.2 支持的数据结构

| 类型 | 说明 | 示例 |
|------|------|------|
| SCALAR | 标量字段 | 登记时间、房屋面积 |
| OBJECT | 对象字段 | 转出方 {name, id_type, id_number} |
| TABLE | 表格字段 | 交易明细 [ {日期, 金额, 对方}, ... ] |

---

## 2. OCR 结果解析

### 2.1 解析算法

```python
def parse_ocr_result_to_fields(ocr_json: dict) -> list[dict]:
    """
    将 OCR JSON 解析为结构化字段

    Args:
        ocr_json: OCR 返回的原始 JSON

    Returns:
        字段列表
    """
    fields = []

    for field_key, field_value in ocr_json.items():
        if field_value is None:
            continue

        if isinstance(field_value, str):
            # SCALAR 类型
            fields.append({
                "field_key": field_key,
                "field_category": "SCALAR",
                "parent_key": None,
                "line_index": 0,
                "field_value": field_value
            })

        elif isinstance(field_value, dict):
            # OBJECT 类型
            for child_key, child_value in field_value.items():
                if child_value is not None:
                    fields.append({
                        "field_key": child_key,
                        "field_category": "SCALAR",  # 对象内的字段也是 SCALAR
                        "parent_key": field_key,      # 父级键名
                        "line_index": 0,
                        "field_value": str(child_value)
                    })

        elif isinstance(field_value, list):
            # TABLE 类型
            for line_index, line_item in enumerate(field_value):
                if isinstance(line_item, dict):
                    for child_key, child_value in line_item.items():
                        if child_value is not None:
                            fields.append({
                                "field_key": child_key,
                                "field_category": "SCALAR",  # 表格内的字段也是 SCALAR
                                "parent_key": field_key,    # 表格名称
                                "line_index": line_index,   # 行索引
                                "field_value": str(child_value)
                            })

    return fields
```

### 2.2 解析示例

**输入 OCR JSON**:
```json
{
  "登记时间": null,
  "审核日期": "2024-01-15",
  "发证日期": "2024-01-20",
  "转出方": {
    "name": "张三",
    "id_type": "身份证",
    "id_number": "110101199001011234"
  },
  "交易明细": [
    {"日期": "2024-01-01", "金额": "500000", "对方": "甲公司"},
    {"日期": "2024-01-15", "金额": "300000", "对方": "乙公司"}
  ]
}
```

**解析后字段 (bdc_ocr_result_fields)**:
| field_key | field_category | parent_key | line_index | field_value |
|-----------|---------------|-----------|------------|-------------|
| 登记时间 | SCALAR | NULL | 0 | NULL |
| 审核日期 | SCALAR | NULL | 0 | 2024-01-15 |
| 发证日期 | SCALAR | NULL | 0 | 2024-01-20 |
| name | SCALAR | 转出方 | 0 | 张三 |
| id_type | SCALAR | 转出方 | 0 | 身份证 |
| id_number | SCALAR | 转出方 | 0 | 110101199001011234 |
| 日期 | SCALAR | 交易明细 | 0 | 2024-01-01 |
| 金额 | SCALAR | 交易明细 | 0 | 500000 |
| 对方 | SCALAR | 交易明细 | 0 | 甲公司 |
| 日期 | SCALAR | 交易明细 | 1 | 2024-01-15 |
| 金额 | SCALAR | 交易明细 | 1 | 300000 |
| 对方 | SCALAR | 交易明细 | 1 | 乙公司 |

---

## 3. 优先级合并

### 3.1 合并算法

```python
def merge_to_business_fields(
    parsed_fields: list[dict],
    template_mappings: list[dict]
) -> list[dict]:
    """
    将解析后的字段按优先级合并为业务字段

    Args:
        parsed_fields: 解析后的字段列表 (来自 bdc_ocr_result_fields)
        template_mappings: 模板字段映射配置 (来自 bdc_template_field_mapping)

    Returns:
        合并后的业务字段列表 (写入 bdc_ocr_result_union)
    """
    # 构建字段查找字典
    fields_dict = {f["field_key"]: f for f in parsed_fields}

    union_results = []

    for mapping in template_mappings:
        business_field_id = mapping["business_field_id"]
        business_field_name = mapping["business_field_name"]
        source_mappings = sorted(
            mapping["source_fields"],
            key=lambda x: x["priority"]
        )  # 按优先级排序

        # 收集所有候选值
        all_candidates = []
        selected_value = None
        selected_source = None
        selected_confidence = None

        for source in source_mappings:
            field_key = source["source_field_key"]
            if field_key in fields_dict:
                field = fields_dict[field_key]
                if field["field_value"]:
                    all_candidates.append({
                        "field": field_key,
                        "value": field["field_value"],
                        "confidence": field.get("field_confidence")
                    })
                    if selected_value is None:
                        selected_value = field["field_value"]
                        selected_source = field_key
                        selected_confidence = field.get("field_confidence")

        # 创建合并结果
        union_results.append({
            "business_field_id": business_field_id,
            "business_field_name": business_field_name,
            "field_value": selected_value,
            "field_confidence": selected_confidence,
            "source_field_key": selected_source,
            "source_values": all_candidates
        })

    return union_results
```

### 3.2 合并示例

**模板配置**:
| business_field_id | business_field_name | source_field_key | priority |
|------------------|--------------------|-----------------|----------|
| djrq | 登记时间 | 登记时间 | 1 |
| djrq | 登记时间 | 审核日期 | 2 |
| djrq | 登记时间 | 发证日期 | 3 |

**输入字段 (bdc_ocr_result_fields)**:
| field_key | field_value | field_confidence |
|-----------|-------------|-----------------|
| 登记时间 | NULL | - |
| 审核日期 | 2024-01-15 | 0.92 |
| 发证日期 | 2024-01-20 | 0.88 |

**合并结果 (bdc_ocr_result_union)**:
| business_field_id | business_field_name | field_value | source_field_key | source_values |
|------------------|--------------------|-------------|-----------------|---------------|
| djrq | 登记时间 | 2024-01-15 | 审核日期 | [{"field":"审核日期","value":"2024-01-15","confidence":0.92},{"field":"发证日期","value":"2024-01-20","confidence":0.88}] |

---

## 4. 审核流程

### 4.1 审核状态机

```
字段解析完成 → 自动审核 → 人工审核（如需要）→ 最终结果
                    ↓
              置信度 ≥ 0.9 → auto_approved
              置信度 < 0.7 → 需人工审核
              其他 → 根据规则判断
```

### 4.2 自动审核规则

```python
def auto_audit_field(field: dict) -> dict:
    """
    自动审核字段

    Returns:
        审核状态和决策
    """
    confidence = field.get("field_confidence", 0)

    if field.get("field_value") is None:
        return {
            "audit_status": "pending",
            "audit_decision": "empty",
            "audit_rule": "empty_value"
        }

    if confidence >= 0.9:
        return {
            "audit_status": "approved",
            "audit_decision": "confirmed",
            "audit_rule": "high_confidence"
        }

    if confidence < 0.7:
        return {
            "audit_status": "pending",
            "audit_decision": None,
            "audit_rule": "low_confidence"
        }

    # 0.7 <= confidence < 0.9
    return {
        "audit_status": "approved",
        "audit_decision": "confirmed",
        "audit_rule": "medium_confidence"
    }
```

---

## 5. 相关文档

| 文档 | 说明 |
|------|------|
| `docs/04-data-model/table-spec.md` | 表结构详细设计 |
| `docs/04-data-model/erd.md` | ER 图设计 |

---

**文档版本**: 2.0
**创建时间**: 2026-03-18
**最后更新**: 2026-04-21
