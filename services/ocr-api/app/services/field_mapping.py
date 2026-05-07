"""
字段映射引擎

负责将 OCR 返回的原始 JSON 解析为结构化字段，并支持优先级合并到业务字段。
"""
from typing import Any


def parse_ocr_result_to_fields(ocr_json: dict) -> list[dict]:
    """
    将 OCR JSON 解析为结构化字段

    Args:
        ocr_json: OCR 返回的原始 JSON

    Returns:
        字段列表，每条记录包含:
        - field_key: 字段标识
        - field_category: SCALAR/OBJECT/TABLE
        - field_value: 字段值
        - field_confidence: 置信度
        - field_bbox: 边界框
        - field_page: 页码
        - parent_key: 父级键名（OBJECT/TABLE 类型）
        - line_index: 行索引（TABLE 类型）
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
                "field_value": field_value,
                "field_confidence": None,
                "field_bbox": None,
                "field_page": None,
            })

        elif isinstance(field_value, dict):
            # OBJECT 类型
            for child_key, child_value in field_value.items():
                if child_value is None:
                    continue
                if isinstance(child_value, dict) and "value" in child_value:
                    # 标准格式 {value, confidence, bbox, ...}
                    fields.append({
                        "field_key": child_key,
                        "field_category": "SCALAR",
                        "parent_key": field_key,
                        "line_index": 0,
                        "field_value": str(child_value.get("value", "")),
                        "field_confidence": child_value.get("confidence"),
                        "field_bbox": child_value.get("bbox"),
                        "field_page": child_value.get("page"),
                    })
                elif isinstance(child_value, str):
                    fields.append({
                        "field_key": child_key,
                        "field_category": "SCALAR",
                        "parent_key": field_key,
                        "line_index": 0,
                        "field_value": child_value,
                        "field_confidence": None,
                        "field_bbox": None,
                        "field_page": None,
                    })
                elif isinstance(child_value, (int, float, bool)):
                    fields.append({
                        "field_key": child_key,
                        "field_category": "SCALAR",
                        "parent_key": field_key,
                        "line_index": 0,
                        "field_value": str(child_value),
                        "field_confidence": None,
                        "field_bbox": None,
                        "field_page": None,
                    })

        elif isinstance(field_value, list):
            # TABLE 类型
            for line_index, line_item in enumerate(field_value):
                if isinstance(line_item, dict):
                    for child_key, child_value in line_item.items():
                        if child_value is None:
                            continue
                        if isinstance(child_value, dict) and "value" in child_value:
                            fields.append({
                                "field_key": child_key,
                                "field_category": "SCALAR",
                                "parent_key": field_key,
                                "line_index": line_index,
                                "field_value": str(child_value.get("value", "")),
                                "field_confidence": child_value.get("confidence"),
                                "field_bbox": child_value.get("bbox"),
                                "field_page": child_value.get("page"),
                            })
                        elif isinstance(child_value, str):
                            fields.append({
                                "field_key": child_key,
                                "field_category": "SCALAR",
                                "parent_key": field_key,
                                "line_index": line_index,
                                "field_value": child_value,
                                "field_confidence": None,
                                "field_bbox": None,
                                "field_page": None,
                            })
                        elif isinstance(child_value, (int, float, bool)):
                            fields.append({
                                "field_key": child_key,
                                "field_category": "SCALAR",
                                "parent_key": field_key,
                                "line_index": line_index,
                                "field_value": str(child_value),
                                "field_confidence": None,
                                "field_bbox": None,
                                "field_page": None,
                            })

    return fields


def merge_to_business_fields(
    parsed_fields: list[dict],
    template_mappings: list[dict],
) -> list[dict]:
    """
    将解析后的字段按优先级合并为业务字段

    Args:
        parsed_fields: 解析后的字段列表 (来自 parse_ocr_result_to_fields)
        template_mappings: 模板字段映射配置，每项包含:
            - business_field_id: 业务字段ID
            - business_field_name: 业务字段名称
            - source_fields: 来源字段列表，按 priority 排序

    Returns:
        合并后的业务字段列表
    """
    # 构建字段查找字典 {(field_key, parent_key, line_index): field}
    fields_dict: dict[tuple, dict] = {}
    for f in parsed_fields:
        key = (f["field_key"], f.get("parent_key"), f.get("line_index", 0))
        fields_dict[key] = f

    # 按 parent_key + line_index 分组的字段
    grouped_fields: dict[str, list[dict]] = {}
    for f in parsed_fields:
        parent = f.get("parent_key") or f["field_key"]
        if parent not in grouped_fields:
            grouped_fields[parent] = []
        grouped_fields[parent].append(f)

    union_results = []

    for mapping in template_mappings:
        business_field_id = mapping["business_field_id"]
        business_field_name = mapping["business_field_name"]
        source_fields = mapping.get("source_fields", [])

        if not source_fields:
            # 没有来源字段配置，直接跳过
            union_results.append({
                "business_field_id": business_field_id,
                "business_field_name": business_field_name,
                "field_value": None,
                "field_confidence": None,
                "source_field_key": None,
                "source_values": [],
            })
            continue

        # 按优先级排序
        sorted_sources = sorted(source_fields, key=lambda x: x.get("priority", 999))

        # 收集所有候选值
        all_candidates = []
        selected_value = None
        selected_source = None
        selected_confidence = None

        for source in sorted_sources:
            source_key = source["source_field_key"]
            parent_key = source.get("parent_key")

            # 在分组中查找匹配字段
            if parent_key and parent_key in grouped_fields:
                # 先在指定 parent_key 中查找
                for f in grouped_fields[parent_key]:
                    if f["field_key"] == source_key and f["field_value"]:
                        all_candidates.append({
                            "field": source_key,
                            "parent_key": parent_key,
                            "value": f["field_value"],
                            "confidence": f.get("field_confidence"),
                        })
                        if selected_value is None:
                            selected_value = f["field_value"]
                            selected_source = source_key
                            selected_confidence = f.get("field_confidence")
                        break
            else:
                # 在所有字段中查找
                for f in parsed_fields:
                    if f["field_key"] == source_key and f["field_value"]:
                        all_candidates.append({
                            "field": source_key,
                            "parent_key": f.get("parent_key"),
                            "value": f["field_value"],
                            "confidence": f.get("field_confidence"),
                        })
                        if selected_value is None:
                            selected_value = f["field_value"]
                            selected_source = source_key
                            selected_confidence = f.get("field_confidence")
                        break

        # 创建合并结果
        union_results.append({
            "business_field_id": business_field_id,
            "business_field_name": business_field_name,
            "field_value": selected_value,
            "field_confidence": selected_confidence,
            "source_field_key": selected_source,
            "source_values": all_candidates,
        })

    return union_results


def auto_audit_field(field: dict) -> dict:
    """
    自动审核字段

    Args:
        field: 包含 field_value 和 field_confidence 的字段

    Returns:
        审核状态和决策
    """
    confidence = field.get("field_confidence")
    field_value = field.get("field_value")

    if not field_value:
        return {
            "audit_status": "pending",
            "audit_decision": "empty",
            "audit_rule": "empty_value",
        }

    if confidence is None:
        # 没有置信度，根据是否有值判断
        return {
            "audit_status": "approved",
            "audit_decision": "confirmed",
            "audit_rule": "no_confidence_data",
        }

    if confidence >= 0.9:
        return {
            "audit_status": "approved",
            "audit_decision": "confirmed",
            "audit_rule": "high_confidence",
        }

    if confidence < 0.7:
        return {
            "audit_status": "pending",
            "audit_decision": None,
            "audit_rule": "low_confidence",
        }

    # 0.7 <= confidence < 0.9
    return {
        "audit_status": "approved",
        "audit_decision": "confirmed",
        "audit_rule": "medium_confidence",
    }
