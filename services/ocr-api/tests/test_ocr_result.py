"""
OCR Result 实体测试

测试 bdc_ocr_result、bdc_ocr_result_fields、bdc_ocr_result_union 三张表的 CRUD 操作。
"""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime

from app.models import OcrResult, OcrResultField, OcrResultUnion


class TestOcrResultModel:
    """OcrResult 模型测试"""

    def test_ocr_result_has_required_fields(self):
        """验证 OcrResult 模型包含所有必需字段"""
        # 业务上下文字段
        assert hasattr(OcrResult, 'business_id')
        assert hasattr(OcrResult, 'business_type')
        assert hasattr(OcrResult, 'division_id')
        assert hasattr(OcrResult, 'archive_id')
        assert hasattr(OcrResult, 'archive_type')

        # OCR 结果字段
        assert hasattr(OcrResult, 'ocr_result_json')

        # 解析状态字段
        assert hasattr(OcrResult, 'parse_status')
        assert hasattr(OcrResult, 'parse_error')

        # 审核状态字段
        assert hasattr(OcrResult, 'audit_status')
        assert hasattr(OcrResult, 'audit_type')
        assert hasattr(OcrResult, 'audit_rule')
        assert hasattr(OcrResult, 'audited_by')
        assert hasattr(OcrResult, 'audited_at')
        assert hasattr(OcrResult, 'audit_comment')

        # 同步状态字段
        assert hasattr(OcrResult, 'is_synced')
        assert hasattr(OcrResult, 'synced_at')
        assert hasattr(OcrResult, 'sync_fail_reason')

    def test_ocr_result_has_no_old_fields(self):
        """验证 OcrResult 模型不包含已废弃的旧字段"""
        assert not hasattr(OcrResult, 'field_name')
        assert not hasattr(OcrResult, 'field_value')
        assert not hasattr(OcrResult, 'confidence')
        assert not hasattr(OcrResult, 'source_field_id')
        assert not hasattr(OcrResult, 'field_bbox')


class TestOcrResultFieldModel:
    """OcrResultField 模型测试"""

    def test_ocr_result_field_has_required_fields(self):
        """验证 OcrResultField 模型包含所有必需字段"""
        # 字段标识
        assert hasattr(OcrResultField, 'ocr_result_id')
        assert hasattr(OcrResultField, 'field_key')
        assert hasattr(OcrResultField, 'field_category')

        # 字段值
        assert hasattr(OcrResultField, 'field_value')
        assert hasattr(OcrResultField, 'field_confidence')
        assert hasattr(OcrResultField, 'field_bbox')
        assert hasattr(OcrResultField, 'field_page')

        # 层级定位
        assert hasattr(OcrResultField, 'parent_key')
        assert hasattr(OcrResultField, 'line_index')

        # 审核状态
        assert hasattr(OcrResultField, 'audit_status')
        assert hasattr(OcrResultField, 'audit_decision')
        assert hasattr(OcrResultField, 'field_corrected_value')
        assert hasattr(OcrResultField, 'audited_by')
        assert hasattr(OcrResultField, 'audited_at')
        assert hasattr(OcrResultField, 'audit_comment')

    def test_ocr_result_field_has_no_source_field_id(self):
        """验证 OcrResultField 模型不包含已废弃的 source_field_id 字段"""
        assert not hasattr(OcrResultField, 'source_field_id')


class TestOcrResultUnionModel:
    """OcrResultUnion 模型测试"""

    def test_ocr_result_union_has_required_fields(self):
        """验证 OcrResultUnion 模型包含所有必需字段"""
        # 档案信息（冗余存储）
        assert hasattr(OcrResultUnion, 'business_id')
        assert hasattr(OcrResultUnion, 'business_type')
        assert hasattr(OcrResultUnion, 'division_id')
        assert hasattr(OcrResultUnion, 'archive_id')
        assert hasattr(OcrResultUnion, 'archive_type')
        assert hasattr(OcrResultUnion, 'ocr_template_id')

        # 业务字段标识
        assert hasattr(OcrResultUnion, 'business_field_id')
        assert hasattr(OcrResultUnion, 'business_field_name')

        # 最终值
        assert hasattr(OcrResultUnion, 'field_value')
        assert hasattr(OcrResultUnion, 'field_confidence')
        assert hasattr(OcrResultUnion, 'source_field_key')
        assert hasattr(OcrResultUnion, 'source_values')

        # 审核状态
        assert hasattr(OcrResultUnion, 'audit_status')
        assert hasattr(OcrResultUnion, 'audited_by')
        assert hasattr(OcrResultUnion, 'audited_at')
        assert hasattr(OcrResultUnion, 'field_corrected_value')
        assert hasattr(OcrResultUnion, 'audit_comment')


class TestOcrResultRelationship:
    """OcrResult 关联关系测试"""

    def test_ocr_result_has_fields_relationship(self):
        """验证 OcrResult 有 fields 关联"""
        assert hasattr(OcrResult, 'fields')

    def test_ocr_result_has_unions_relationship(self):
        """验证 OcrResult 有 unions 关联"""
        assert hasattr(OcrResult, 'unions')

    def test_ocr_result_has_subtask_relationship(self):
        """验证 OcrResult 有 subtask 关联"""
        assert hasattr(OcrResult, 'subtask')
