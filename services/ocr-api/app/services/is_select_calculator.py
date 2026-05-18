"""
is_select 计算器 (from bdc_ocr_v1.7)

两阶段优先级计算：
- Phase 1: 所有字段 is_select=0
- Phase 2: 按业务字段聚合，结合档案类型优先级计算 is_select
"""

from collections import defaultdict
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from app.services.field_classification import (
    get_archive_type_priority,
    normalize_field_name,
)


@dataclass
class ParsedFieldInfo:
    """解析后的字段信息（用于 is_select 计算）"""
    field_name: str  # 标准化后的字段名
    field_value: str
    archive_type: str  # 档案类型代码，如 "djsqs"
    img_type: Optional[str] = None  # 兼容性别名


def compute_is_select(
    parsed_fields: List[ParsedFieldInfo],
) -> Dict[int, int]:
    """
    根据档案类型优先级计算 is_select 值

    规则：
    - 只有一个来源 → is_select=1
    - 有 field_img_type_priority 配置：
      - 最高优先级档案类型 is_select=1
      - 该档案类型内重复条目 is_select=2
      - 其他档案类型 is_select=0
    - 无配置但有多来源：第一个 is_select=1，其他 is_select=0

    参数:
        parsed_fields: 解析后的字段列表

    返回:
        {field_index: is_select_value}
        is_select: 0=未选, 1=最优, 2=同档案类型重复项
    """
    if not parsed_fields:
        return {}

    result: Dict[int, int] = {}

    # 按字段名分组
    fname_groups: Dict[str, List[int]] = defaultdict(list)
    for i, pf in enumerate(parsed_fields):
        normalized = normalize_field_name(pf.field_name)
        fname_groups[normalized].append(i)

    for fname, indices in fname_groups.items():
        if len(indices) == 1:
            # 只有一个来源 → is_select=1
            result[indices[0]] = 1
            continue

        # 有多个来源，检查是否有优先级配置
        priority_list = _get_priority_list_for_field(fname)

        if priority_list:
            # 有优先级配置：按档案类型优先级选择
            _compute_with_priority(
                parsed_fields, indices, fname, priority_list, result
            )
        else:
            # 无配置：第一个 is_select=1，其他 is_select=0
            result[indices[0]] = 1
            for i in indices[1:]:
                result[i] = 0

    return result


def _get_priority_list_for_field(field_name: str) -> Optional[List[str]]:
    """获取字段的档案类型优先级列表"""
    # 先尝试标准化名称
    normalized = normalize_field_name(field_name)
    from app.services.field_classification import ARCHIVE_TYPE_PRIORITY

    if normalized in ARCHIVE_TYPE_PRIORITY:
        return ARCHIVE_TYPE_PRIORITY[normalized]
    if field_name in ARCHIVE_TYPE_PRIORITY:
        return ARCHIVE_TYPE_PRIORITY[field_name]
    return None


def _compute_with_priority(
    parsed_fields: List[ParsedFieldInfo],
    indices: List[int],
    field_name: str,
    priority_list: List[str],
    result: Dict[int, int],
) -> None:
    """有优先级配置时的 is_select 计算"""
    # 找到最高优先级的条目
    selected_idx: Optional[int] = None
    selected_prio = len(priority_list) + 1

    for i in indices:
        pf = parsed_fields[i]
        archive = (pf.archive_type or "").lower()
        if not archive and pf.img_type:
            archive = pf.img_type.lower()

        try:
            prio = priority_list.index(archive)
        except ValueError:
            prio = len(priority_list)

        if prio < selected_prio:
            selected_prio = prio
            selected_idx = i

    if selected_idx is None:
        # 无有效匹配，第一个 is_select=1
        result[indices[0]] = 1
        return

    # 统计每个档案类型出现了多少次
    img_type_count: Dict[str, int] = defaultdict(int)
    img_type_first_idx: Dict[str, int] = {}

    for i in indices:
        pf = parsed_fields[i]
        key = (pf.archive_type or pf.img_type or "").lower()
        img_type_count[key] += 1
        if key not in img_type_first_idx:
            img_type_first_idx[key] = i

    # 最高优先级档案类型的第一个条目 is_select=1
    result[selected_idx] = 1

    # 该档案类型的其他条目 is_select=2（如果出现多次）
    selected_key = (
        parsed_fields[selected_idx].archive_type
        or parsed_fields[selected_idx].img_type
        or ""
    ).lower()

    for i in indices:
        if i == selected_idx:
            continue
        key = (parsed_fields[i].archive_type or parsed_fields[i].img_type or "").lower()
        if key == selected_key:
            result[i] = 2
        else:
            result[i] = 0


def compute_is_select_from_dicts(
    fields: List[Dict[str, Any]],
    archive_type_field: str = "archive_type",
    img_type_field: str = "img_type",
) -> Dict[int, int]:
    """
    从字段字典列表计算 is_select（便捷封装）

    参数:
        fields: 字段字典列表，每个包含 field_name, field_value, archive_type, img_type
        archive_type_field: archive_type 字段名
        img_type_field: img_type 字段名

    返回:
        {field_index: is_select_value}
    """
    parsed: List[ParsedFieldInfo] = []
    for f in fields:
        parsed.append(
            ParsedFieldInfo(
                field_name=f.get("field_name", f.get("field_key", "")),
                field_value=f.get("field_value", ""),
                archive_type=f.get(archive_type_field, ""),
                img_type=f.get(img_type_field, ""),
            )
        )
    return compute_is_select(parsed)