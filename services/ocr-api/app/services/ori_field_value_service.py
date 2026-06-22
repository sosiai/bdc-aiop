"""
标准值回查与 is_same 比对服务

移植自 bdc_ocr_v1.7 OriFieldValueFillService，适配 PostgreSQL。
职责：
  1. 将 OcrResultField.ori_field_value 与 OCR 提取值（field_value）比对
  2. 写入 is_same（1=一致, 0=不一致）
  3. 支持日期格式化、中文数字转换、全角转半角等归一化操作
"""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from datetime import datetime
from typing import Any

_FULLWIDTH_DIGIT_TRANS = str.maketrans("０１２３４５６７８９", "0123456789")
_CN_NUMERAL_RE = re.compile(
    r"[零〇一二三四五六七八九十百千万萬亿億两壹贰貳叁參肆伍陆陸柒捌玖拾佰仟]+"
)
_CLEAN_TEXT_RE = re.compile(
    r"[\s　,，。．.、;；:/\\|·•_~\-－—()（）【】\[\]{}<>《》]"
)
_DATE_RE = re.compile(
    r"^(\d{4})[-/\.年](\d{1,2})[-/\.月](\d{1,2})(?:日)?$"
)

# 字段名别名：OCR 提取的别名字段 → 标准字段名
FIELD_ALIAS_MAP: dict[str, str] = {
    "坐落地址": "坐落",
    "土地坐落": "坐落",
    "建筑面积": "房屋面积",
    "调查面积": "房屋面积",
}

# 房屋结构标准化映射
HOUSE_STRUCTURE_CANONICAL_MAP: dict[str, str] = {
    "钢筋混凝土": "钢筋混凝土",
    "钢混": "钢筋混凝土",
    "钢砼": "钢筋混凝土",
    "钢筋砼": "钢筋混凝土",
    "混合": "混合",
    "砖木": "砖木",
    "砖混": "砖混",
}


# ---------------------------------------------------------------------------
# 内部归一化工具
# ---------------------------------------------------------------------------

def _parse_and_format_date(value: str) -> str | None:
    """解析多种日期格式，返回 yyyy-MM-dd，解析失败返回 None"""
    if not value:
        return None
    value = str(value).strip().translate(_FULLWIDTH_DIGIT_TRANS)
    value = value.replace("年", "-").replace("月", "-").replace("日", "")
    value = value.replace(".", "-").replace("/", "-")
    value = value.replace("T", " ").split(" ")[0].strip()

    if re.fullmatch(r"\d{8}", value):
        try:
            return datetime.strptime(value, "%Y%m%d").strftime("%Y-%m-%d")
        except ValueError:
            return None

    m = _DATE_RE.match(value)
    if m:
        year, month, day = m.groups()
        try:
            return datetime(int(year), int(month), int(day)).strftime("%Y-%m-%d")
        except ValueError:
            return None
    return None


def _chinese_numeral_to_int(text: str) -> int | None:
    """简单的中文数字 → 整数转换（仅支持常见场景）"""
    digit_map = {
        "零": 0, "〇": 0, "一": 1, "壹": 1, "二": 2, "贰": 2, "貳": 2,
        "三": 3, "叁": 3, "參": 3, "四": 4, "肆": 4, "五": 5, "伍": 5,
        "六": 6, "陆": 6, "陸": 6, "七": 7, "柒": 7, "八": 8, "捌": 8,
        "九": 9, "玖": 9, "两": 2,
    }
    unit_map = {"十": 10, "拾": 10, "百": 100, "佰": 100, "千": 1000, "仟": 1000,
                "万": 10000, "萬": 10000, "亿": 100000000, "億": 100000000}

    if not text:
        return None
    result = 0
    current = 0
    for ch in text:
        if ch in digit_map:
            current = digit_map[ch]
        elif ch in unit_map:
            unit = unit_map[ch]
            if unit >= 10000:
                result = (result + current) * unit
                current = 0
            else:
                current = (current or 1) * unit
        else:
            return None
        result += current if ch in unit_map and unit_map[ch] < 10000 else 0
    return result + current if current else result


def _convert_chinese_numerals(text: str) -> str:
    if not text:
        return ""

    def _replace(m: re.Match) -> str:
        converted = _chinese_numeral_to_int(m.group(0))
        return str(converted) if converted is not None else m.group(0)

    return _CN_NUMERAL_RE.sub(_replace, text)


def _normalize_text(value: Any) -> str:
    """归一化文本：全角→半角、中文数字转换、去除标点空白"""
    text = str(value or "").strip()
    if not text:
        return ""
    text = text.translate(_FULLWIDTH_DIGIT_TRANS)
    text = _convert_chinese_numerals(text)
    text = _CLEAN_TEXT_RE.sub("", text)
    return text


def _normalize_area(value: str) -> str | None:
    """面积归一化：保留 4 位小数（仅做全角转半角和空白去除，保留小数点）"""
    text = str(value or "").strip().translate(_FULLWIDTH_DIGIT_TRANS)
    # 去除非数字/小数点字符（单位、空白等），但保留小数点
    text = re.sub(r"[^\d.]", "", text)
    if not text:
        return None
    try:
        d = Decimal(text)
        return str(d.quantize(Decimal("0.0001")))
    except InvalidOperation:
        return None


_BUILDING_NO_RE = re.compile(r"(?<!\d)(\d+)(?=(?:号楼|幢|栋|座))")
_AREA_LABEL_PATTERNS = [
    re.compile(r"(?:房屋)?建筑面积\s*[:：]?\s*(-?\d+(?:\.\d+)?)"),
    re.compile(r"套内建筑面积\s*[:：]?\s*(-?\d+(?:\.\d+)?)"),
    re.compile(r"房屋面积\s*[:：]?\s*(-?\d+(?:\.\d+)?)"),
    re.compile(r"调查面积\s*[:：]?\s*(-?\d+(?:\.\d+)?)"),
]


def _extract_building_numbers(value: str) -> list[str]:
    """从"12号楼"、"三幢"等文本中提取楼幢号数字（来自 bdc_ocr_v1.7）"""
    text = str(value or "").strip().translate(_FULLWIDTH_DIGIT_TRANS)
    if not text:
        return []
    text = _convert_chinese_numerals(text)
    numbers = []
    numbers.extend(_BUILDING_NO_RE.findall(text))
    if re.fullmatch(r"\d+", text):
        numbers.append(text)
    return list(dict.fromkeys(numbers))


def _normalize_decimal_text(value: str) -> str:
    """从文本中提取并归一化小数（来自 bdc_ocr_v1.7）"""
    text = str(value or "").strip().translate(_FULLWIDTH_DIGIT_TRANS)
    if not text:
        return ""
    match = re.search(r"-?\d+(?:\.\d+)?", text.replace(",", ""))
    if not match:
        return _normalize_text(text)
    try:
        decimal_value = Decimal(match.group(0)).normalize()
    except InvalidOperation:
        return _normalize_text(text)
    if decimal_value == decimal_value.to_integral():
        return str(decimal_value.to_integral())
    return format(decimal_value, "f").rstrip("0").rstrip(".")


def _normalize_house_structure(value: str) -> str:
    text = _normalize_text(value)
    for key, canonical in HOUSE_STRUCTURE_CANONICAL_MAP.items():
        if key in text:
            return canonical
    return text


# ---------------------------------------------------------------------------
# 字段值标准化（来自 bdc_ocr_v1.7 build_field_value_result）
# ---------------------------------------------------------------------------

def build_field_value_result(
    field_name: str,
    field_value: str | None,
    field_value_mapping: dict[str, dict[str, str]] | None = None,
) -> str:
    """
    将 OCR 提取的字段值标准化为规范格式（来自 bdc_ocr_v1.7）。

    规则：
    - 日期字段 → yyyy-MM-dd
    - 总层数 → 首个数字
    - 楼幢号 → 提取楼幢号数字
    - 面积字段 → 提取小数
    - 房屋结构 → 标准化词汇（钢混→钢筋混凝土）
    - 现不动产权证号 → 去除 Xx 前缀
    - 人名/坐落/室号部位 → 归一化文本
    - 未知字段 → 原值不变
    """
    original_field_name = str(field_name or "").strip()
    std_name = FIELD_ALIAS_MAP.get(original_field_name, original_field_name)
    value = str(field_value or "").strip()
    if not value:
        return ""

    if std_name == "登记时间":
        parsed_date = _parse_and_format_date(value)
        return parsed_date if parsed_date is not None else value

    if std_name == "总层数":
        normalized = _normalize_text(value)
        digits = re.findall(r"\d+", normalized)
        if digits:
            return digits[0]
        return normalized or value

    if std_name == "楼幢号":
        numbers = _extract_building_numbers(value)
        if numbers:
            return numbers[0]
        return _normalize_text(value) or value

    if std_name == "房屋面积":
        text = value.translate(_FULLWIDTH_DIGIT_TRANS)
        compact_text = text.replace(",", "")
        for pattern in _AREA_LABEL_PATTERNS:
            matches = pattern.findall(compact_text)
            if matches:
                return matches[-1]
        match = re.search(r"-?\d+(?:\.\d+)?", compact_text)
        if match:
            return match.group(0)
        return _normalize_text(value) or value

    if std_name == "房屋结构":
        normalized = _normalize_house_structure(value)
        return normalized or value

    if std_name == "现不动产权证号":
        normalized = _normalize_text(value)
        return normalized.lstrip("Xx")

    if std_name == "房屋性质":
        mapping = (field_value_mapping or {}).get("房屋性质", {})
        mapped_value = mapping.get(value, value)
        normalized = _normalize_text(mapped_value)
        return normalized or mapped_value

    if std_name in {"房屋所有权人", "坐落", "室号部位"}:
        normalized = _normalize_text(value)
        return normalized or value

    return value


# ---------------------------------------------------------------------------
# 核心比对函数
# ---------------------------------------------------------------------------

def compute_is_same(
    field_name: str,
    ocr_value: str | None,
    ori_value: str | None,
) -> int:
    """
    比对 OCR 提取值与原始系统值，返回 is_same（1=一致, 0=不一致）。

    根据字段名选择不同的比对策略：
    - 日期字段：格式化为 yyyy-MM-dd 再比较
    - 面积字段：归一化为 4 位小数再比较
    - 房屋结构：标准化词汇后比较
    - 其他：归一化文本后比较
    """
    if ori_value is None or str(ori_value).strip() in {"", "null", "None"}:
        return 0
    if ocr_value is None or str(ocr_value).strip() == "":
        return 0

    # 字段名别名处理
    std_name = FIELD_ALIAS_MAP.get(field_name, field_name)

    # 日期字段
    date_fields = {"登记时间", "竣工日期", "签订时间", "终止时间", "注销日期", "设定日期", "发证时间", "发证日期"}
    if std_name in date_fields:
        ocr_fmt = _parse_and_format_date(str(ocr_value))
        ori_fmt = _parse_and_format_date(str(ori_value))
        if not ocr_fmt or not ori_fmt:
            return 0
        return 1 if ocr_fmt == ori_fmt else 0

    # 面积字段
    area_fields = {"建筑面积", "调查面积", "房屋面积", "宗地面积", "土地面积", "使用权面积", "发证面积", "出租面积", "抵押面积"}
    if std_name in area_fields:
        ocr_area = _normalize_area(str(ocr_value))
        ori_area = _normalize_area(str(ori_value))
        if not ocr_area or not ori_area:
            return 0
        return 1 if ocr_area == ori_area else 0

    # 房屋结构
    if std_name == "房屋结构":
        return 1 if _normalize_house_structure(str(ocr_value)) == _normalize_house_structure(str(ori_value)) else 0

    # 通用文本比对
    return 1 if _normalize_text(str(ocr_value)) == _normalize_text(str(ori_value)) else 0


def fill_is_same_for_fields(fields: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    批量计算字段列表中每条记录的 is_same，并回写到 dict 中。

    Args:
        fields: 包含 field_key/field_value/ori_field_value 的字段列表（dict 格式）

    Returns:
        原列表（就地修改），每条 dict 增加 is_same 键
    """
    for f in fields:
        field_name = f.get("field_key") or ""
        f["is_same"] = compute_is_same(
            field_name=field_name,
            ocr_value=f.get("field_value"),
            ori_value=f.get("ori_field_value"),
        )
    return fields
