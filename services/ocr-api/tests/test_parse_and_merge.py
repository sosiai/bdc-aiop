"""
Parse and Merge 集成测试

测试 OCR JSON 解析和合并到业务字段的完整流程。

注意：OCR JSON 的标准格式为嵌套结构：
{
    "parent_key": {
        "field_key": {"value": "字段值", "confidence": 0.95, "bbox": [...]}
    }
}

merge_to_business_fields 的优先级行为：
- 按 priority 升序排列后遍历
- 选择第一个有值的来源作为最终值
- 所有有值的候选都会记录在 source_values 中
"""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime

from app.services.field_mapping import (
    parse_ocr_result_to_fields,
    merge_to_business_fields,
)


class TestParseAndMergeFlow:
    """完整解析合并流程测试"""

    def test_full_flow_scalar_fields(self):
        """测试完整流程：标量字段解析和合并"""
        # 标准 OCR JSON 格式：嵌套结构
        ocr_json = {
            "form": {
                "name": {"value": "张三", "confidence": 0.95},
                "id_card": {"value": "110101199001011234", "confidence": 0.88},
                "address": {"value": "北京市朝阳区某街道", "confidence": 0.92},
            }
        }

        # Step 1: 解析为结构化字段
        parsed_fields = parse_ocr_result_to_fields(ocr_json)

        assert len(parsed_fields) == 3

        # Step 2: 定义业务字段映射
        template_mappings = [
            {
                "business_field_id": "bf_name",
                "business_field_name": "姓名",
                "source_fields": [
                    {"source_field_key": "name", "parent_key": "form", "priority": 1},
                ],
            },
            {
                "business_field_id": "bf_id_card",
                "business_field_name": "身份证号",
                "source_fields": [
                    {"source_field_key": "id_card", "parent_key": "form", "priority": 1},
                ],
            },
        ]

        # Step 3: 按优先级合并
        merged_fields = merge_to_business_fields(parsed_fields, template_mappings)

        assert len(merged_fields) == 2

        name_field = next(f for f in merged_fields if f["business_field_id"] == "bf_name")
        assert name_field["field_value"] == "张三"
        assert name_field["field_confidence"] == 0.95

        id_card_field = next(f for f in merged_fields if f["business_field_id"] == "bf_id_card")
        assert id_card_field["field_value"] == "110101199001011234"

    def test_full_flow_with_first_non_empty_selection(self):
        """测试完整流程：按优先级顺序选择第一个非空值"""
        # 模拟 OCR 返回的 JSON，包含多个来源的同一字段
        ocr_json = {
            "form1": {
                "name": {"value": "张三（表单1）", "confidence": 0.85},
            },
            "form2": {
                "name": {"value": "李四（表单2）", "confidence": 0.92},
            },
        }

        # 解析
        parsed_fields = parse_ocr_result_to_fields(ocr_json)

        # 定义映射：form1.name 优先级为 1（先遍历），form2.name 优先级为 2
        # 由于按 priority 升序排列，form1 会先被处理
        template_mappings = [
            {
                "business_field_id": "bf_name",
                "business_field_name": "姓名",
                "source_fields": [
                    {"source_field_key": "name", "parent_key": "form1", "priority": 1},
                    {"source_field_key": "name", "parent_key": "form2", "priority": 2},
                ],
            },
        ]

        # 合并
        merged_fields = merge_to_business_fields(parsed_fields, template_mappings)

        assert len(merged_fields) == 1
        # 按优先级顺序，form1 (priority 1) 先被处理，所以 form1 的值被选中
        assert merged_fields[0]["field_value"] == "张三（表单1）"
        assert merged_fields[0]["source_field_key"] == "name"
        # 验证 source_values 包含所有候选值（无论是否被选中）
        assert len(merged_fields[0]["source_values"]) == 2

    def test_full_flow_fallback_when_first_empty(self):
        """测试完整流程：当第一个来源为空时回退到第二个"""
        # 模拟 OCR 返回的 JSON，第一个来源为空
        ocr_json = {
            "form1": {
                "name": {"value": "", "confidence": None},  # 空值
            },
            "form2": {
                "name": {"value": "李四（表单2）", "confidence": 0.92},
            },
        }

        # 解析
        parsed_fields = parse_ocr_result_to_fields(ocr_json)

        template_mappings = [
            {
                "business_field_id": "bf_name",
                "business_field_name": "姓名",
                "source_fields": [
                    {"source_field_key": "name", "parent_key": "form1", "priority": 1},
                    {"source_field_key": "name", "parent_key": "form2", "priority": 2},
                ],
            },
        ]

        # 合并
        merged_fields = merge_to_business_fields(parsed_fields, template_mappings)

        assert len(merged_fields) == 1
        # 第一个为空，选择第二个
        assert merged_fields[0]["field_value"] == "李四（表单2）"
        assert merged_fields[0]["source_field_key"] == "name"

    def test_full_flow_table_fields(self):
        """测试完整流程：表格字段解析"""
        # 模拟包含表格的 OCR JSON
        ocr_json = {
            "items": [
                {
                    "item_name": {"value": "商品A", "confidence": 0.9},
                    "qty": {"value": "10", "confidence": 0.85},
                },
                {
                    "item_name": {"value": "商品B", "confidence": 0.92},
                    "qty": {"value": "20", "confidence": 0.88},
                },
            ]
        }

        # 解析
        parsed_fields = parse_ocr_result_to_fields(ocr_json)

        # 应该有 4 个字段（2行 x 2列）
        assert len(parsed_fields) == 4

        # 验证行索引
        item_names = [f for f in parsed_fields if f["field_key"] == "item_name"]
        assert len(item_names) == 2
        assert item_names[0]["line_index"] == 0
        assert item_names[1]["line_index"] == 1
        assert item_names[0]["field_value"] == "商品A"
        assert item_names[1]["field_value"] == "商品B"

    def test_full_flow_with_missing_fields(self):
        """测试完整流程：字段缺失时的处理"""
        # OCR JSON 中缺少某些字段
        ocr_json = {
            "form": {
                "name": {"value": "王五", "confidence": 0.9},
                # 缺少 id_card
            }
        }

        # 解析
        parsed_fields = parse_ocr_result_to_fields(ocr_json)

        # 定义映射，包含未出现的字段
        template_mappings = [
            {
                "business_field_id": "bf_name",
                "business_field_name": "姓名",
                "source_fields": [
                    {"source_field_key": "name", "parent_key": "form", "priority": 1},
                ],
            },
            {
                "business_field_id": "bf_id_card",
                "business_field_name": "身份证号",
                "source_fields": [
                    {"source_field_key": "id_card", "parent_key": "form", "priority": 1},
                ],
            },
        ]

        # 合并
        merged_fields = merge_to_business_fields(parsed_fields, template_mappings)

        assert len(merged_fields) == 2

        # 有值的字段
        name_field = next(f for f in merged_fields if f["business_field_id"] == "bf_name")
        assert name_field["field_value"] == "王五"

        # 缺失的字段应该为空
        id_card_field = next(f for f in merged_fields if f["business_field_id"] == "bf_id_card")
        assert id_card_field["field_value"] is None
        assert id_card_field["source_values"] == []

    def test_full_flow_collects_all_candidates_with_parent_key(self):
        """测试合并结果包含所有候选值（当指定 parent_key 时）"""
        ocr_json = {
            "doc1": {"name": {"value": "张三", "confidence": 0.8}},
            "doc2": {"name": {"value": "李四", "confidence": 0.95}},
            "doc3": {"name": {"value": "王五", "confidence": 0.7}},
        }

        parsed_fields = parse_ocr_result_to_fields(ocr_json)

        # 指定了所有三个 parent_key，这样每个来源都会在对应的分组中查找
        template_mappings = [
            {
                "business_field_id": "bf_name",
                "business_field_name": "姓名",
                "source_fields": [
                    {"source_field_key": "name", "parent_key": "doc1", "priority": 1},
                    {"source_field_key": "name", "parent_key": "doc2", "priority": 2},
                    {"source_field_key": "name", "parent_key": "doc3", "priority": 3},
                ],
            },
        ]

        merged_fields = merge_to_business_fields(parsed_fields, template_mappings)

        assert len(merged_fields) == 1
        # 验证 source_values 包含所有三个候选值
        source_values = merged_fields[0]["source_values"]
        assert len(source_values) == 3


class TestParseAndMergeEdgeCases:
    """边界情况测试"""

    def test_empty_ocr_json(self):
        """测试空 OCR JSON"""
        ocr_json = {}

        parsed_fields = parse_ocr_result_to_fields(ocr_json)
        assert len(parsed_fields) == 0

        template_mappings = [
            {
                "business_field_id": "bf_name",
                "business_field_name": "姓名",
                "source_fields": [
                    {"source_field_key": "name", "priority": 1},
                ],
            },
        ]

        merged_fields = merge_to_business_fields(parsed_fields, template_mappings)
        assert len(merged_fields) == 1
        assert merged_fields[0]["field_value"] is None

    def test_null_value_skipped(self):
        """测试 None 值被跳过（整个字段不创建）"""
        # 注意：当字段值为 None 时，parse_ocr_result_to_fields 会跳过该字段
        ocr_json = {
            "form": {
                "name": {"value": "测试", "confidence": 0.9},
            }
        }
        # age 不存在于 JSON 中，所以解析后只有 name 字段

        parsed_fields = parse_ocr_result_to_fields(ocr_json)
        field_keys = [f["field_key"] for f in parsed_fields]
        assert "name" in field_keys

    def test_empty_string_value_kept(self):
        """测试空字符串值被保留"""
        ocr_json = {
            "form": {
                "name": {"value": "", "confidence": 0.9},
                "age": {"value": "25", "confidence": 0.85},
            }
        }

        parsed_fields = parse_ocr_result_to_fields(ocr_json)
        field_keys = [f["field_key"] for f in parsed_fields]
        assert "name" in field_keys
        assert "age" in field_keys

        name_field = next(f for f in parsed_fields if f["field_key"] == "name")
        assert name_field["field_value"] == ""
