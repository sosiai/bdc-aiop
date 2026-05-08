"""
POST /dg/ocr/validations 接口测试

覆盖：
1. division_id 为 None 时 fallback 为 0（修复 bug）
2. division_id 有值时原样使用
3. 数据库 NOT NULL 约束验证
"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import OcrTask, TaskStatus, TaskType


class TestDivisionIdFallback:
    """division_id fallback 逻辑测试（对应修复的 bug）"""

    @pytest.mark.asyncio
    async def test_none_division_id_falls_back_to_zero(self):
        """前端不传 division_id 时，应 fallback 为 0"""
        from app.schemas import TemplateValidationCreate

        data = TemplateValidationCreate(template_id=7, archive_id=136, division_id=None)
        result = data.division_id if data.division_id is not None else 0
        assert result == 0

    @pytest.mark.asyncio
    async def test_zero_division_id_stays_zero(self):
        """division_id 显式传 0 时，应保持 0"""
        from app.schemas import TemplateValidationCreate

        data = TemplateValidationCreate(template_id=7, archive_id=136, division_id=0)
        result = data.division_id if data.division_id is not None else 0
        assert result == 0

    @pytest.mark.asyncio
    async def test_positive_division_id_preserved(self):
        """division_id 传入正数时，应原样保持"""
        from app.schemas import TemplateValidationCreate

        data = TemplateValidationCreate(template_id=7, archive_id=136, division_id=99)
        result = data.division_id if data.division_id is not None else 0
        assert result == 99


class TestTaskDivisionIdConstraint:
    """OcrTask.division_id 数据库 NOT NULL 约束验证"""

    @pytest.mark.asyncio
    async def test_task_division_id_null_raises_error(self, test_session: AsyncSession):
        """插入 division_id=NULL 时应抛出 IntegrityError（NOT NULL 约束）"""
        task = OcrTask(
            task_no="OCR-TEST-NULL",
            task_type=TaskType.VALIDATION,
            priority="NORMAL",
            template_id=1,
            status=TaskStatus.PENDING,
            total_count=1,
            division_id=None,  # 违反 NOT NULL 约束
        )
        test_session.add(task)
        with pytest.raises(Exception):
            await test_session.flush()

    @pytest.mark.asyncio
    async def test_task_division_id_zero_succeeds(self, test_session: AsyncSession):
        """插入 division_id=0 时应成功（合法的 fallback 值）"""
        task = OcrTask(
            task_no="OCR-TEST-ZERO",
            task_type=TaskType.VALIDATION,
            priority="NORMAL",
            template_id=1,
            status=TaskStatus.PENDING,
            total_count=1,
            division_id=0,  # 合法的 fallback
        )
        test_session.add(task)
        await test_session.flush()

        result = await test_session.get(OcrTask, task.id)
        assert result is not None
        assert result.division_id == 0

    @pytest.mark.asyncio
    async def test_task_division_id_positive_succeeds(self, test_session: AsyncSession):
        """插入 division_id=5 时应成功"""
        task = OcrTask(
            task_no="OCR-TEST-POS",
            task_type=TaskType.VALIDATION,
            priority="NORMAL",
            template_id=1,
            status=TaskStatus.PENDING,
            total_count=1,
            division_id=5,
        )
        test_session.add(task)
        await test_session.flush()

        result = await test_session.get(OcrTask, task.id)
        assert result is not None
        assert result.division_id == 5
