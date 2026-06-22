"""
字段映射引擎

负责将 OCR 返回的原始 JSON 解析为结构化字段，并支持优先级合并到业务字段。
"""
from collections.abc import Iterable
from typing import Any
import json

from app.services.field_classification import (
    get_field_type_class,
    normalize_field_name,
)
from app.services.ori_field_value_service import build_field_value_result


def _normalize_key(key: Any) -> str:
    return str(key).strip()


def _to_scalar_string(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, str):
        return value
    if isinstance(value, (list, dict)):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def _normalize_bbox(bbox: Any) -> list[float] | None:
    if not isinstance(bbox, Iterable) or isinstance(bbox, (str, bytes, dict)):
        return None
    values = [float(v) for v in bbox if isinstance(v, (int, float))]
    return values if len(values) == 4 else None


def _is_field_object(node: Any) -> bool:
    return isinstance(node, dict) and "value" in node


def _map_rh_names_by_role(
    parsed_fields: list[dict],
    role_config: dict[str, str] | None = None,
) -> list[dict]:
    """
    按"权利人角色"将通用"权利人名称"映射为角色专属名称（来自 bdc_ocr_v1.7）。

    对 field_type_class=2（权利人信息）的字段：
    1. 按 (parent_key, line_index) 分组
    2. 读取每组的"权利人角色"值
    3. 将"权利人名称"重命名为角色专属名称（如"房屋所有权人"）
    4. 为证件类字段的 source_name 补充角色前缀
    """
    from app.services.field_classification import (
        RIGHTS_HOLDER_FIELD_NAME_BY_ROLE,
        RIGHTS_HOLDER_CERTIFICATE_FIELDS,
    )

    config = role_config or RIGHTS_HOLDER_FIELD_NAME_BY_ROLE
    if not config:
        return parsed_fields

    # 收集每组 (parent_key, line_index) 的角色和各字段索引
    role_by_group: dict[tuple, str] = {}
    rh_name_indices: list[tuple[tuple, int]] = []
    cert_field_indices: list[tuple[tuple, int]] = []

    for i, pf in enumerate(parsed_fields):
        if pf.get("field_type_class") != 2:
            continue
        group_key = (pf.get("parent_key"), pf.get("line_index", 0))
        # 使用 normalized_key 或 field_key 匹配"权利人角色"
        nk = pf.get("normalized_key") or pf.get("field_key", "")

        if nk == "权利人角色" and pf.get("field_value"):
            role_by_group[group_key] = str(pf["field_value"]).strip()
        elif nk == "权利人名称":
            rh_name_indices.append((group_key, i))
        elif nk in RIGHTS_HOLDER_CERTIFICATE_FIELDS:
            cert_field_indices.append((group_key, i))

    # 将"权利人名称"按角色重命名
    for group_key, idx in rh_name_indices:
        role = role_by_group.get(group_key, "")
        if role and role in config:
            new_name = config[role]
            parsed_fields[idx]["field_key"] = new_name
            parsed_fields[idx]["normalized_key"] = new_name
            # 更新 field_value_result（角色专属名称可能需要重新标准化）
            parsed_fields[idx]["field_value_result"] = build_field_value_result(
                new_name, parsed_fields[idx].get("field_value")
            )

    # 为证件类字段补充角色前缀
    for group_key, idx in cert_field_indices:
        role = role_by_group.get(group_key, "")
        if not role:
            continue
        owner_field_name = config.get(role, "")
        if not owner_field_name:
            continue
        pf = parsed_fields[idx]
        source_name = (pf.get("source_name") or pf.get("field_key") or "").strip()
        if not source_name:
            continue
        prefix = f"{owner_field_name}-"
        if source_name.startswith(prefix):
            continue
        parsed_fields[idx]["source_name"] = f"{prefix}{source_name}"

    return parsed_fields


def parse_ocr_result_to_fields(
    ocr_json: dict,
    apply_normalization: bool = True,
    archive_type: str | None = None,
) -> list[dict]:
    """
    将 OCR JSON 解析为结构化字段

    支持三类输入：
    - 标量字段对象：{"name": "...", "value": "...", "bbox": [...], "page": 1}
    - 普通对象：{"房屋信息": {...}}
    - 对象数组：{"房屋信息": [{...}, {...}]}

    特殊处理：当输入包含 raw_json 嵌套时（如 glm-ocr 新格式），
    自动从 raw_json 中提取字段而不是从顶层提取。

    新增功能（来自 bdc_ocr_v1.7）：
    - apply_normalization: 是否应用字段名标准化（初审时间→登记时间等）
    - archive_type: 档案类型代码，用于 is_select 计算
    - 返回字段增加 normalized_key（标准化后的字段名）和 field_type_class（1/2/3）
    """
    fields: list[dict[str, Any]] = []
    field_order = 0

    # 特殊处理：如果输入包含 raw_json 嵌套，先用 raw_json 提取
    if isinstance(ocr_json, dict) and "raw_json" in ocr_json and isinstance(ocr_json["raw_json"], dict):
        raw_json = ocr_json["raw_json"]
        # 如果 raw_json 包含类似 {"字段名": {"name":..., "value":..., "bbox":..., "page":...}} 的结构
        # 直接从 raw_json 提取，不再从顶层遍历
        has_valid_field_objects = any(
            isinstance(v, dict) and "value" in v and "name" in v
            for v in raw_json.values()
        )
        if has_valid_field_objects:
            ocr_json = raw_json

    def append_field(
        *,
        field_key: str,
        field_path: str,
        field_value: Any,
        source_name: str | None = None,
        field_confidence: float | None = None,
        field_bbox: list[float] | None = None,
        field_page: int | None = None,
        parent_key: str | None = None,
        line_index: int = 0,
        field_category: str = "SCALAR",
        field_type: str = "scalar",
    ) -> None:
        nonlocal field_order
        # 字段名标准化（来自 bdc_ocr_v1.7）
        normalized_key = normalize_field_name(field_key) if apply_normalization else field_key
        # 字段类型分类：1=房屋信息, 2=权利人信息, 3=权证及业务信息
        field_type_class = get_field_type_class(field_key) if apply_normalization else None
        # 字段值标准化（来自 bdc_ocr_v1.7）
        # 使用 source_name（业务字段名）进行标准化，因为 field_key 可能是 "value"
        field_value_str = _to_scalar_string(field_value)
        fvr_field_name = source_name or (parent_key if field_key == "value" else field_key)
        fvr = build_field_value_result(fvr_field_name, field_value_str) if apply_normalization else ""
        fields.append({
            "field_key": field_key,
            "field_category": field_category,
            "field_path": field_path,
            "source_name": source_name or field_key,
            "field_order": field_order,
            "field_type": field_type,
            "parent_key": parent_key,
            "line_index": line_index,
            "field_value": field_value_str,
            "field_confidence": field_confidence,
            "field_bbox": field_bbox,
            "field_page": field_page,
            # 新增字段（来自 bdc_ocr_v1.7）
            "normalized_key": normalized_key,
            "field_type_class": field_type_class,
            "field_value_result": fvr,
            "is_select": 0,  # Phase 1: 初始为 0
            "archive_type": archive_type,
        })
        field_order += 1

    def walk(node: Any, path_parts: list[str], parent_key: str | None, line_index: int) -> None:
        if node is None:
            return

        if _is_field_object(node):
            # 兼容老逻辑：顶层 {"count": {"value": 100, ...}} 解析为 field_key="value", parent_key="count"
            if len(path_parts) == 1:
                field_key = "value"
                current_parent_key = _normalize_key(path_parts[-1])
            else:
                field_key = _normalize_key(path_parts[-1]) if path_parts else _normalize_key(node.get("name") or "")
                current_parent_key = parent_key
            append_field(
                field_key=field_key,
                field_path=".".join(path_parts) if path_parts else field_key,
                field_value=node.get("value"),
                source_name=_normalize_key(node.get("name") or field_key),
                field_confidence=node.get("confidence"),
                field_bbox=_normalize_bbox(node.get("bbox")),
                field_page=node.get("page"),
                parent_key=current_parent_key,
                line_index=line_index,
                field_category="TABLE" if current_parent_key is not None else "SCALAR",
                field_type="array_item" if current_parent_key is not None else "scalar",
            )
            return

        if isinstance(node, dict):
            current_parent_key = _normalize_key(path_parts[-1]) if path_parts else parent_key
            for child_key_raw, child_value in node.items():
                child_key = _normalize_key(child_key_raw)

                child_path = [*path_parts, child_key]
                if isinstance(child_value, list):
                    for idx, item in enumerate(child_value):
                        walk(item, [f"{child_key}[{idx}]"], child_key, idx)
                    continue

                if isinstance(child_value, dict):
                    if _is_field_object(child_value):
                        walk(child_value, child_path, current_parent_key, line_index)
                    else:
                        walk(child_value, child_path, current_parent_key, line_index)
                    continue

                if child_value is None:
                    continue

                append_field(
                    field_key=child_key,
                    field_path=".".join(child_path),
                    field_value=child_value,
                    source_name=child_key,
                    field_bbox=None,
                    field_page=None,
                    parent_key=current_parent_key,
                    line_index=line_index,
                    field_category="TABLE" if current_parent_key is not None else "SCALAR",
                    field_type="array_item" if current_parent_key is not None else "scalar",
                )
            return

        if isinstance(node, list):
            for idx, item in enumerate(node):
                walk(item, [f"{path_parts[-1]}[{idx}]"], path_parts[-1] if path_parts else None, idx)
            return

        if path_parts:
            append_field(
                field_key=_normalize_key(path_parts[-1]),
                field_path=".".join(path_parts),
                field_value=node,
                source_name=_normalize_key(path_parts[-1]),
                parent_key=parent_key,
                line_index=line_index,
                field_category="TABLE" if parent_key is not None else "SCALAR",
                field_type="array_item" if parent_key is not None else "scalar",
            )

    walk(ocr_json, [], None, 0)

    # 权利人角色映射（来自 bdc_ocr_v1.7）：将通用"权利人名称"按角色重命名
    if apply_normalization:
        _map_rh_names_by_role(fields)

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
