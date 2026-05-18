"""
is_select 计算测试 (from bdc_ocr_v1.7)

测试两阶段 is_select 计算逻辑。
"""

import pytest
from app.services.is_select_calculator import (
    compute_is_select,
    compute_is_select_from_dicts,
    ParsedFieldInfo,
)


class TestIsSelectSingleArchive:
    """单档案类型无冲突测试"""

    def test_single_field_is_select_1(self):
        """只有一个字段来源，is_select 应该是 1"""
        fields = [
            ParsedFieldInfo(
                field_name="登记时间",
                field_value="2024-01-01",
                archive_type="djsqs",
            ),
        ]
        result = compute_is_select(fields)
        assert result[0] == 1

    def test_multiple_fields_different_names_is_select_1(self):
        """不同字段名各自只有一个来源，都应该是 is_select=1"""
        fields = [
            ParsedFieldInfo(field_name="登记时间", field_value="2024-01-01", archive_type="djsqs"),
            ParsedFieldInfo(field_name="楼幢号", field_value="1号楼", archive_type="djsqs"),
            ParsedFieldInfo(field_name="建筑面积", field_value="100", archive_type="djsqs"),
        ]
        result = compute_is_select(fields)
        assert result[0] == 1
        assert result[1] == 1
        assert result[2] == 1


class TestIsSelectMultipleArchives:
    """多档案类型优先级测试"""

    def test_highest_priority_wins(self):
        """最高优先级的档案类型应该是 is_select=1"""
        # 登记时间：djsqs(0), qz(1), sps(2)
        fields = [
            ParsedFieldInfo(field_name="登记时间", field_value="2024-01-01", archive_type="qz"),
            ParsedFieldInfo(field_name="登记时间", field_value="2024-01-02", archive_type="djsqs"),
            ParsedFieldInfo(field_name="登记时间", field_value="2024-01-03", archive_type="sps"),
        ]
        result = compute_is_select(fields)
        # djsqs 优先级最高(0)，应该是 1
        assert result[1] == 1
        # qz 优先级(1)，应该是 0
        assert result[0] == 0
        # sps 优先级(2)，应该是 0
        assert result[2] == 0

    def test_same_priority_different_values(self):
        """同一字段不同档案类型不同值，取最高优先级"""
        fields = [
            ParsedFieldInfo(field_name="登记时间", field_value="2024-01-01", archive_type="djsqs"),
            ParsedFieldInfo(field_name="登记时间", field_value="2024-01-02", archive_type="qz"),
        ]
        result = compute_is_select(fields)
        # djsqs 优先级更高，is_select=1
        assert result[0] == 1
        # qz 优先级更低，is_select=0
        assert result[1] == 0


class TestIsSelectDuplicatesWithinArchive:
    """同档案类型内重复项测试"""

    def test_same_archive_multiple_entries(self):
        """同一档案类型出现多次，第二个应该是 is_select=2"""
        fields = [
            ParsedFieldInfo(field_name="权利人名称", field_value="张三", archive_type="djsqs"),
            ParsedFieldInfo(field_name="权利人名称", field_value="李四", archive_type="djsqs"),
            ParsedFieldInfo(field_name="权利人名称", field_value="王五", archive_type="xfwqz"),
        ]
        result = compute_is_select(fields)
        # djsqs 第一个 is_select=1
        assert result[0] == 1
        # djsqs 第二个 is_select=2（同档案类型重复）
        assert result[1] == 2
        # xfwqz is_select=0
        assert result[2] == 0

    def test_three_entries_same_archive(self):
        """同一档案类型出现三次"""
        fields = [
            ParsedFieldInfo(field_name="权利人名称", field_value="张三", archive_type="djsqs"),
            ParsedFieldInfo(field_name="权利人名称", field_value="李四", archive_type="djsqs"),
            ParsedFieldInfo(field_name="权利人名称", field_value="王五", archive_type="djsqs"),
        ]
        result = compute_is_select(fields)
        # 第一个 is_select=1
        assert result[0] == 1
        # 第二、三个 is_select=2
        assert result[1] == 2
        assert result[2] == 2


class TestIsSelectNoPriorityConfig:
    """无优先级配置测试"""

    def test_no_config_first_wins(self):
        """无优先级配置时，第一个 is_select=1，其他 is_select=0"""
        # 建筑面积 没有配置优先级（不在 ARCHIVE_TYPE_PRIORITY 中）
        fields = [
            ParsedFieldInfo(field_name="建筑面积", field_value="100", archive_type="djsqs"),
            ParsedFieldInfo(field_name="建筑面积", field_value="200", archive_type="mmht"),
        ]
        result = compute_is_select(fields)
        # 第一个 is_select=1
        assert result[0] == 1
        # 其他 is_select=0
        assert result[1] == 0


class TestIsSelectMixedScenarios:
    """混合场景测试"""

    def test_multiple_fields_with_different_priorities(self):
        """多字段各自有不同的优先级配置"""
        fields = [
            # 登记时间：djsqs 优先级最高
            ParsedFieldInfo(field_name="登记时间", field_value="2024-01-01", archive_type="qz"),
            ParsedFieldInfo(field_name="登记时间", field_value="2024-01-02", archive_type="djsqs"),
            # 权利人名称：djsqs 优先级最高
            ParsedFieldInfo(field_name="权利人名称", field_value="张三", archive_type="xfwqz"),
            ParsedFieldInfo(field_name="权利人名称", field_value="李四", archive_type="djsqs"),
        ]
        result = compute_is_select(fields)
        # 登记时间：djsqs(1) > qz(0)
        assert result[1] == 1
        assert result[0] == 0
        # 权利人名称：djsqs(1) > xfwqz(0)
        assert result[3] == 1
        assert result[2] == 0


class TestIsSelectFromDicts:
    """便捷封装测试"""

    def test_compute_from_dicts(self):
        """测试从字典列表计算 is_select"""
        fields = [
            {"field_name": "登记时间", "field_value": "2024-01-01", "archive_type": "djsqs"},
            {"field_name": "登记时间", "field_value": "2024-01-02", "archive_type": "qz"},
            {"field_name": "登记时间", "field_value": "2024-01-03", "archive_type": "sps"},
        ]
        result = compute_is_select_from_dicts(fields)
        # djsqs 优先级最高
        assert result[0] == 1
        assert result[1] == 0
        assert result[2] == 0

    def test_compute_with_img_type_fallback(self):
        """测试使用 img_type 作为 archive_type 的后备"""
        fields = [
            {"field_name": "登记时间", "field_value": "2024-01-01", "archive_type": "", "img_type": "djsqs"},
        ]
        result = compute_is_select_from_dicts(fields)
        assert result[0] == 1


class TestIsSelectEdgeCases:
    """边界情况测试"""

    def test_empty_list(self):
        """空列表"""
        result = compute_is_select([])
        assert result == {}

    def test_all_same_value(self):
        """完全相同的字段值"""
        fields = [
            ParsedFieldInfo(field_name="登记时间", field_value="2024-01-01", archive_type="djsqs"),
            ParsedFieldInfo(field_name="登记时间", field_value="2024-01-01", archive_type="qz"),
        ]
        result = compute_is_select(fields)
        # djsqs 优先级高
        assert result[0] == 1
        assert result[1] == 0

    def test_archive_type_case_insensitive(self):
        """archive_type 不区分大小写"""
        fields = [
            ParsedFieldInfo(field_name="登记时间", field_value="2024-01-01", archive_type="DJSQS"),
            ParsedFieldInfo(field_name="登记时间", field_value="2024-01-02", archive_type="qz"),
        ]
        result = compute_is_select(fields)
        # DJSQS 应该和 djsqs 有相同优先级
        assert result[0] == 1