"""
字段映射引擎测试
"""
import pytest
from app.services.field_mapping import (
    parse_ocr_result_to_fields,
    merge_to_business_fields,
    auto_audit_field,
)


class TestParseOcrResultToFields:
    """parse_ocr_result_to_fields 测试"""

    def test_parse_scalar_string_field(self):
        """测试解析标量字符串字段"""
        ocr_json = {"name": "张三", "age": "25"}
        result = parse_ocr_result_to_fields(ocr_json)

        assert len(result) == 2

        name_field = next(f for f in result if f["field_key"] == "name")
        assert name_field["field_category"] == "SCALAR"
        assert name_field["field_value"] == "张三"
        assert name_field["parent_key"] is None

    def test_parse_object_field_with_confidence(self):
        """测试解析对象字段（含置信度）"""
        ocr_json = {
            "person": {
                "name": {"value": "李四", "confidence": 0.95, "bbox": [0, 0, 100, 50]},
                "age": {"value": "30", "confidence": 0.88},
            }
        }
        result = parse_ocr_result_to_fields(ocr_json)

        assert len(result) == 2

        name_field = next(f for f in result if f["field_key"] == "name")
        assert name_field["field_value"] == "李四"
        assert name_field["field_confidence"] == 0.95
        assert name_field["field_bbox"] == [0, 0, 100, 50]
        assert name_field["parent_key"] == "person"

    def test_parse_object_field_simple_string(self):
        """测试解析对象字段（简单字符串值）"""
        ocr_json = {"person": {"name": "王五", "city": "北京"}}
        result = parse_ocr_result_to_fields(ocr_json)

        name_field = next(f for f in result if f["field_key"] == "name")
        assert name_field["field_value"] == "王五"
        assert name_field["parent_key"] == "person"

    def test_parse_table_field(self):
        """测试解析表格字段"""
        ocr_json = {
            "items": [
                {"item": {"value": "商品A", "confidence": 0.9}, "qty": {"value": "10", "confidence": 0.85}},
                {"item": {"value": "商品B", "confidence": 0.92}, "qty": {"value": "20", "confidence": 0.8}},
            ]
        }
        result = parse_ocr_result_to_fields(ocr_json)

        # 每个表格行有2个字段，共2行
        assert len(result) == 4

        # 检查行索引
        item_fields = [f for f in result if f["field_key"] == "item"]
        assert item_fields[0]["line_index"] == 0
        assert item_fields[1]["line_index"] == 1

    def test_parse_null_value_skipped(self):
        """测试解析时跳过空值"""
        ocr_json = {"name": "测试", "age": None, "city": ""}
        result = parse_ocr_result_to_fields(ocr_json)

        # age 为 None 应该跳过，city 为空字符串应该保留
        field_keys = [f["field_key"] for f in result]
        assert "name" in field_keys
        assert "age" not in field_keys  # None 值跳过
        assert "city" in field_keys  # 空字符串保留

    def test_parse_number_values(self):
        """测试解析数值类型"""
        ocr_json = {
            "count": {"value": 100, "confidence": 0.9},
        }
        result = parse_ocr_result_to_fields(ocr_json)

        # count 是 OBJECT 类型，value 是其子字段
        value_field = next(f for f in result if f["field_key"] == "value")
        assert value_field["field_value"] == "100"  # 转为字符串
        assert value_field["parent_key"] == "count"

        # 注意: 顶层数值类型 (如 price: 99.5) 目前不会被处理
        # 这是 field_mapping.py 的已知限制


class TestMergeToBusinessFields:
    """merge_to_business_fields 测试"""

    def test_merge_with_priority(self):
        """测试按优先级合并字段"""
        parsed_fields = [
            {"field_key": "name_cn", "parent_key": "person", "field_value": "张三", "field_confidence": 0.85},
            {"field_key": "name_en", "parent_key": "person", "field_value": "Zhang San", "field_confidence": 0.95},
        ]

        template_mappings = [
            {
                "business_field_id": "bf_name",
                "business_field_name": "姓名",
                "source_fields": [
                    {"source_field_key": "name_cn", "parent_key": "person", "priority": 2},
                    {"source_field_key": "name_en", "parent_key": "person", "priority": 1},
                ],
            }
        ]

        result = merge_to_business_fields(parsed_fields, template_mappings)

        assert len(result) == 1
        assert result[0]["business_field_id"] == "bf_name"
        assert result[0]["field_value"] == "Zhang San"  # 高优先级
        assert result[0]["field_confidence"] == 0.95

    def test_merge_no_source_fields(self):
        """测试没有来源字段配置"""
        parsed_fields = [
            {"field_key": "name", "parent_key": None, "field_value": "测试", "field_confidence": 0.9},
        ]

        template_mappings = [
            {
                "business_field_id": "bf_name",
                "business_field_name": "姓名",
                "source_fields": [],
            }
        ]

        result = merge_to_business_fields(parsed_fields, template_mappings)

        assert len(result) == 1
        assert result[0]["field_value"] is None
        assert result[0]["source_values"] == []

    def test_merge_fallback_to_second_priority(self):
        """测试第一个优先级无值时回退到第二个"""
        parsed_fields = [
            {"field_key": "name_cn", "parent_key": "person", "field_value": "", "field_confidence": None},
            {"field_key": "name_en", "parent_key": "person", "field_value": "Zhang San", "field_confidence": 0.9},
        ]

        template_mappings = [
            {
                "business_field_id": "bf_name",
                "business_field_name": "姓名",
                "source_fields": [
                    {"source_field_key": "name_cn", "parent_key": "person", "priority": 1},
                    {"source_field_key": "name_en", "parent_key": "person", "priority": 2},
                ],
            }
        ]

        result = merge_to_business_fields(parsed_fields, template_mappings)

        # 第一个为空，选择第二个
        assert result[0]["field_value"] == "Zhang San"
        assert result[0]["source_field_key"] == "name_en"


class TestAutoAuditField:
    """auto_audit_field 测试"""

    def test_audit_high_confidence(self):
        """测试高置信度自动通过"""
        field = {"field_value": "测试", "field_confidence": 0.95}
        result = auto_audit_field(field)

        assert result["audit_status"] == "approved"
        assert result["audit_decision"] == "confirmed"
        assert result["audit_rule"] == "high_confidence"

    def test_audit_medium_confidence(self):
        """测试中等置信度自动通过"""
        field = {"field_value": "测试", "field_confidence": 0.8}
        result = auto_audit_field(field)

        assert result["audit_status"] == "approved"
        assert result["audit_rule"] == "medium_confidence"

    def test_audit_low_confidence_pending(self):
        """测试低置信度待审核"""
        field = {"field_value": "测试", "field_confidence": 0.5}
        result = auto_audit_field(field)

        assert result["audit_status"] == "pending"
        assert result["audit_decision"] is None
        assert result["audit_rule"] == "low_confidence"

    def test_audit_empty_value(self):
        """测试空值"""
        field = {"field_value": "", "field_confidence": 0.9}
        result = auto_audit_field(field)

        assert result["audit_status"] == "pending"
        assert result["audit_decision"] == "empty"
        assert result["audit_rule"] == "empty_value"

    def test_audit_no_confidence(self):
        """测试无置信度数据但有值"""
        field = {"field_value": "测试", "field_confidence": None}
        result = auto_audit_field(field)

        assert result["audit_status"] == "approved"
        assert result["audit_rule"] == "no_confidence_data"
