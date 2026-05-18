"""
字段分类测试 (from bdc_ocr_v1.7)

测试字段名标准化、字段类型分类和档案类型优先级。
"""

import pytest
from app.services.field_classification import (
    normalize_field_name,
    get_field_type_class,
    get_archive_type_priority,
    get_field_type_name,
    FIELD_NAME_NORMALIZE,
    FIELD_TYPE_CLASSIFICATION,
    ARCHIVE_TYPE_PRIORITY,
    build_field_type_mapping,
)


class TestFieldNameNormalization:
    """字段名标准化测试"""

    def test_初审时间_to_登记时间(self):
        assert normalize_field_name("初审时间") == "登记时间"

    def test_复审时间_to_登记时间(self):
        assert normalize_field_name("复审时间") == "登记时间"

    def test_核定时间_to_登记时间(self):
        assert normalize_field_name("核定时间") == "登记时间"

    def test_审批日期_to_登记时间(self):
        assert normalize_field_name("审批日期") == "登记时间"

    def test_登簿时间_to_登记时间(self):
        assert normalize_field_name("登簿时间") == "登记时间"

    def test_发证日期_to_登记时间(self):
        assert normalize_field_name("发证日期") == "登记时间"

    def test_缮证时间_to_登记时间(self):
        assert normalize_field_name("缮证时间") == "登记时间"

    def test_领证日期_to_登记时间(self):
        assert normalize_field_name("领证日期") == "登记时间"

    def test_登记时间_unchanged(self):
        assert normalize_field_name("登记时间") == "登记时间"

    def test_楼幢号_unchanged(self):
        assert normalize_field_name("楼幢号") == "楼幢号"

    def test_建筑面积_unchanged(self):
        assert normalize_field_name("建筑面积") == "建筑面积"

    def test_权利人名称_unchanged(self):
        assert normalize_field_name("权利人名称") == "权利人名称"

    def test_不动产权证号_unchanged(self):
        assert normalize_field_name("不动产权证号") == "不动产权证号"

    def test_权证号_to_不动产权证号(self):
        assert normalize_field_name("权证号") == "不动产权证号"

    def test_证件号_to_证件号码(self):
        assert normalize_field_name("证件号") == "证件号码"

    def test_unknown_field_unchanged(self):
        assert normalize_field_name("未知字段") == "未知字段"

    def test_empty_field(self):
        assert normalize_field_name("") == ""

    def test_none_field(self):
        assert normalize_field_name(None) is None


class TestFieldTypeClassification:
    """字段类型分类测试"""

    def test_房屋信息_fields(self):
        assert get_field_type_class("楼幢号") == 1
        assert get_field_type_class("总层数") == 1
        assert get_field_type_class("建筑面积") == 1
        assert get_field_type_class("竣工日期") == 1
        assert get_field_type_class("规划用途") == 1
        assert get_field_type_class("坐落") == 1
        assert get_field_type_class("房屋性质") == 1

    def test_权利人信息_fields(self):
        assert get_field_type_class("权利人名称") == 2
        assert get_field_type_class("份额") == 2
        assert get_field_type_class("证件名称") == 2
        assert get_field_type_class("证件号码") == 2
        assert get_field_type_class("共有情况") == 2

    def test_权证及业务信息_fields(self):
        assert get_field_type_class("登记时间") == 3
        assert get_field_type_class("初审时间") == 3  # 标准化后
        assert get_field_type_class("不动产权证号") == 3
        assert get_field_type_class("登簿人") == 3
        assert get_field_type_class("交易价格") == 3

    def test_未知字段(self):
        assert get_field_type_class("未知字段") is None

    def test_标准化后分类(self):
        # 初审时间标准化为登记时间后，应该分类为3
        assert get_field_type_class("初审时间") == 3


class TestArchiveTypePriority:
    """档案类型优先级测试"""

    def test_登记时间_priority_order(self):
        priority = get_archive_type_priority("登记时间", "djsqs")
        assert priority == 0

        priority = get_archive_type_priority("登记时间", "qz")
        assert priority == 1

        priority = get_archive_type_priority("登记时间", "sps")
        assert priority == 2

        priority = get_archive_type_priority("登记时间", "lzpz")
        assert priority == 3

        priority = get_archive_type_priority("登记时间", "xfwqz")
        assert priority == 4

        priority = get_archive_type_priority("登记时间", "slpz")
        assert priority == 5

    def test_权利人名称_priority(self):
        priority = get_archive_type_priority("权利人名称", "djsqs")
        assert priority == 0

        priority = get_archive_type_priority("权利人名称", "xfwqz")
        assert priority == 1

        priority = get_archive_type_priority("权利人名称", "yfwqz")
        assert priority == 2

    def test_楼幢号_priority(self):
        priority = get_archive_type_priority("楼幢号", "djsqs")
        assert priority == 0

        priority = get_archive_type_priority("楼幢号", "djdcb")
        assert priority == 1

    def test_未配置字段(self):
        assert get_archive_type_priority("未配置字段", "djsqs") is None

    def test_未配置的档案类型(self):
        assert get_archive_type_priority("登记时间", "unknown_archive") is None

    def test_不区分大小写(self):
        # DJSQS 在 登记时间 优先级列表中
        assert get_archive_type_priority("登记时间", "DJSQS") == 0
        # 验证 DJDCB 不在 登记时间 优先级列表中（应该返回 None）
        assert get_archive_type_priority("登记时间", "DJDCB") is None


class TestFieldTypeName:
    """字段类型名称测试"""

    def test_房屋信息(self):
        assert get_field_type_name(1) == "房屋信息"

    def test_权利人信息(self):
        assert get_field_type_name(2) == "权利人信息"

    def test_权证及业务信息(self):
        assert get_field_type_name(3) == "权证及业务信息"

    def test_宗地信息(self):
        assert get_field_type_name(4) == "宗地信息"

    def test_未知类型(self):
        assert get_field_type_name(99) == "未知"
        assert get_field_type_name(None) == "未知"


class TestBuildFieldTypeMapping:
    """构建字段类型映射表测试"""

    def test_group_name_map(self):
        group_map, _ = build_field_type_mapping()
        assert "房屋信息" in group_map
        assert "权利人信息" in group_map
        assert "权证及业务信息" in group_map

    def test_flat_name_map(self):
        _, flat_map = build_field_type_mapping()
        assert flat_map.get("楼幢号") == (1, "房屋信息")
        assert flat_map.get("权利人名称") == (2, "权利人信息")
        assert flat_map.get("登记时间") == (3, "权证及业务信息")


class TestFieldClassificationCompleteness:
    """字段分类完整性测试"""

    def test_normalize_has_all_time_variants(self):
        """确保所有时间变体都映射到登记时间"""
        time_variants = [
            "初审时间", "复审时间", "核定时间", "审批日期", "审核日期",
            "受理时间", "申请日期", "收件时间", "购房时间", "登簿时间",
            "发证日期", "缮证时间", "领证日期",
        ]
        for variant in time_variants:
            assert normalize_field_name(variant) == "登记时间", f"{variant} should map to 登记时间"

    def test_房屋信息_has_required_fields(self):
        """确保房屋信息分类包含必需字段"""
        house_fields = ["楼幢号", "总层数", "建筑面积", "竣工日期", "规划用途", "坐落"]
        for field in house_fields:
            assert get_field_type_class(field) == 1, f"{field} should be 房屋信息"

    def test_权利人信息_has_required_fields(self):
        """确保权利人信息分类包含必需字段"""
        person_fields = ["权利人名称", "份额", "证件名称", "证件号码"]
        for field in person_fields:
            assert get_field_type_class(field) == 2, f"{field} should be 权利人信息"

    def test_权证及业务信息_has_required_fields(self):
        """确保权证及业务信息分类包含必需字段"""
        right_fields = ["登记时间", "不动产权证号", "登簿人", "交易价格"]
        for field in right_fields:
            assert get_field_type_class(field) == 3, f"{field} should be 权证及业务信息"

    def test_宗地信息_has_required_fields(self):
        """确保宗地信息分类包含必需字段"""
        land_fields = ["宗地号", "地籍号", "土地证号", "土地面积", "土地用途"]
        for field in land_fields:
            assert get_field_type_class(field) == 4, f"{field} should be 宗地信息"