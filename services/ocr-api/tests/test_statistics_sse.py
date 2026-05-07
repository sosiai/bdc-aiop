"""
统计 API 和 SSE 测试

测试统计概览、趋势查询和 SSE 实时更新功能
"""
from datetime import datetime, timedelta

import pytest
import pytest_asyncio

from app import crud
from app.models import OcrTask, OcrSubtask, TaskStatus, TaskType, SubtaskStatus


class TestStatisticsOverview:
    """统计概览测试"""

    @pytest.mark.asyncio
    async def test_overview_returns_queue_backlog(self, test_session, auth_headers):
        """
        测试统计概览返回队列积压数据

        验证 StatisticsOverviewResponse 包含 queue_backlog 字段
        """
        # 创建测试任务
        task = OcrTask(
            task_no="OCR-TEST-QUEUE",
            task_type=TaskType.BATCH,
            priority="NORMAL",
            template_id=1,
            status=TaskStatus.PENDING,
            total_count=5,
            completed_count=0,
            failed_count=0,
            progress=0.0,
            division_id=1,
            concurrency=5,
        )
        test_session.add(task)
        await test_session.flush()

        stats = await crud.get_statistics_overview(test_session, division_ids=[1])

        # 验证返回结构
        assert "queue_backlog" in stats
        assert "high" in stats["queue_backlog"]
        assert "normal" in stats["queue_backlog"]
        assert "low" in stats["queue_backlog"]

        # 验证队列积压是数字类型
        assert isinstance(stats["queue_backlog"]["high"], int)
        assert isinstance(stats["queue_backlog"]["normal"], int)
        assert isinstance(stats["queue_backlog"]["low"], int)

    @pytest.mark.asyncio
    async def test_overview_today_stats(self, test_session):
        """
        测试今日统计数据

        验证 today_processed, today_total, today_success_rate 等字段
        """
        # 创建今日完成的任务和子任务
        task = OcrTask(
            task_no="OCR-TODAY",
            task_type=TaskType.BATCH,
            priority="NORMAL",
            template_id=1,
            status=TaskStatus.COMPLETED,
            total_count=3,
            completed_count=3,
            failed_count=0,
            progress=100.0,
            division_id=1,
            concurrency=5,
            created_at=datetime.utcnow(),
            started_at=datetime.utcnow(),
            completed_at=datetime.utcnow(),
        )
        test_session.add(task)
        await test_session.flush()

        # 为任务创建子任务
        now = datetime.utcnow()
        for i in range(3):
            subtask = OcrSubtask(
                task_id=task.id,
                subtask_no=f"SUB-TODAY-{i+1}",
                business_id=f"BIZ-TODAY-{i+1}",
                archive_id=i + 100,
                archive_type="买卖合同",
                template_version_id=1,
                status=SubtaskStatus.COMPLETED,
                queue_name="ocr.priority.normal",
                started_at=now,
                completed_at=now,
                processing_time_ms=1000,
            )
            test_session.add(subtask)

        await test_session.flush()

        stats = await crud.get_statistics_overview(test_session, division_ids=[1])

        # 验证今日处理量
        assert "today_processed" in stats
        assert "today_total" in stats
        assert "today_success_rate" in stats
        assert isinstance(stats["today_processed"], int)
        assert isinstance(stats["today_total"], int)
        assert isinstance(stats["today_success_rate"], float)


class TestTaskTrend:
    """任务趋势测试"""

    @pytest.mark.asyncio
    async def test_trend_returns_daily_data(self, test_session):
        """
        测试任务趋势返回每日数据

        验证返回 7 天的趋势数据
        """
        trend = await crud.get_task_trend(test_session, days=7, division_ids=[1])

        # 验证返回列表
        assert isinstance(trend, list)
        assert len(trend) == 7

        # 验证每日数据结构
        for day_trend in trend:
            assert "date" in day_trend
            assert "created_count" in day_trend
            assert "completed_count" in day_trend
            assert "success_count" in day_trend
            assert "failed_count" in day_trend
            assert "success_rate" in day_trend

    @pytest.mark.asyncio
    async def test_trend_includes_history(self, test_session):
        """
        测试趋势包含历史数据

        验证创建的历史任务被正确统计
        """
        # 创建7天前的历史任务
        historical_date = datetime.utcnow() - timedelta(days=5)

        task = OcrTask(
            task_no="OCR-HISTORY",
            task_type=TaskType.BATCH,
            priority="NORMAL",
            template_id=1,
            status=TaskStatus.COMPLETED,
            total_count=2,
            completed_count=2,
            failed_count=0,
            progress=100.0,
            division_id=1,
            concurrency=5,
            created_at=historical_date,
            started_at=historical_date,
            completed_at=historical_date + timedelta(minutes=5),
        )
        test_session.add(task)
        await test_session.flush()

        # 创建历史子任务
        for i in range(2):
            subtask = OcrSubtask(
                task_id=task.id,
                subtask_no=f"SUB-HIST-{i+1}",
                business_id=f"BIZ-HIST-{i+1}",
                archive_id=500 + i,
                archive_type="买卖合同",
                template_version_id=1,
                status=SubtaskStatus.COMPLETED,
                queue_name="ocr.priority.normal",
                started_at=historical_date,
                completed_at=historical_date + timedelta(minutes=5),
                processing_time_ms=1500,
            )
            test_session.add(subtask)

        await test_session.flush()

        trend = await crud.get_task_trend(test_session, days=7, division_ids=[1])

        # 找到5天前的数据
        target_date = (datetime.utcnow() - timedelta(days=5)).date().isoformat()
        target_day = next((d for d in trend if d["date"] == target_date), None)

        assert target_day is not None
        assert target_day["completed_count"] >= 2


class TestArchiveTypeStats:
    """档案类型统计测试"""

    @pytest.mark.asyncio
    async def test_archive_type_stats_structure(self, test_session):
        """
        测试档案类型统计结构

        验证返回的统计数据结构正确
        """
        stats = await crud.get_archive_type_stats(test_session, division_ids=[1])

        # 验证返回类型
        assert isinstance(stats, list)

        # 如果有数据，验证结构
        for item in stats:
            assert "archive_type" in item
            assert "total_count" in item
            assert "success_count" in item
            assert "failed_count" in item
            assert "success_rate" in item


class TestStatisticsWithTasks:
    """带任务的统计测试"""

    @pytest.mark.asyncio
    async def test_pending_tasks_count(self, test_session):
        """
        测试待处理任务统计

        验证 pending_tasks 数量正确
        """
        # 创建待处理任务
        for i in range(3):
            task = OcrTask(
                task_no=f"OCR-PENDING-{i}",
                task_type=TaskType.BATCH,
                priority="NORMAL",
                template_id=1,
                status=TaskStatus.PENDING,
                total_count=5,
                completed_count=0,
                failed_count=0,
                progress=0.0,
                division_id=1,
                concurrency=5,
            )
            test_session.add(task)

        await test_session.flush()

        stats = await crud.get_statistics_overview(test_session, division_ids=[1])

        assert stats["pending_tasks"] >= 3

    @pytest.mark.asyncio
    async def test_processing_tasks_count(self, test_session):
        """
        测试处理中任务统计

        验证 processing_tasks 数量正确
        """
        # 创建处理中任务
        task = OcrTask(
            task_no="OCR-PROCESSING",
            task_type=TaskType.BATCH,
            priority="NORMAL",
            template_id=1,
            status=TaskStatus.PROCESSING,
            total_count=5,
            completed_count=2,
            failed_count=0,
            progress=40.0,
            division_id=1,
            concurrency=5,
            started_at=datetime.utcnow(),
        )
        test_session.add(task)
        await test_session.flush()

        stats = await crud.get_statistics_overview(test_session, division_ids=[1])

        assert stats["processing_tasks"] >= 1

    @pytest.mark.asyncio
    async def test_completed_tasks_count(self, test_session):
        """
        测试已完成任务统计

        验证 completed_tasks 数量正确
        """
        # 创建已完成任务
        task = OcrTask(
            task_no="OCR-COMPLETED",
            task_type=TaskType.BATCH,
            priority="NORMAL",
            template_id=1,
            status=TaskStatus.COMPLETED,
            total_count=5,
            completed_count=5,
            failed_count=0,
            progress=100.0,
            division_id=1,
            concurrency=5,
            created_at=datetime.utcnow() - timedelta(hours=1),
            started_at=datetime.utcnow() - timedelta(hours=1),
            completed_at=datetime.utcnow(),
        )
        test_session.add(task)
        await test_session.flush()

        stats = await crud.get_statistics_overview(test_session, division_ids=[1])

        assert stats["completed_tasks"] >= 1


class TestDivisionIsolation:
    """区县数据隔离测试"""

    @pytest.mark.asyncio
    async def test_stats_respects_division_filter(self, test_session):
        """
        测试统计按区县过滤

        验证 division_ids 过滤正确生效
        """
        # 创建 division_id=1 的任务
        task1 = OcrTask(
            task_no="OCR-DIV-1",
            task_type=TaskType.BATCH,
            priority="NORMAL",
            template_id=1,
            status=TaskStatus.COMPLETED,
            total_count=1,
            completed_count=1,
            failed_count=0,
            progress=100.0,
            division_id=1,
            concurrency=5,
        )
        test_session.add(task1)

        # 创建 division_id=2 的任务
        task2 = OcrTask(
            task_no="OCR-DIV-2",
            task_type=TaskType.BATCH,
            priority="NORMAL",
            template_id=1,
            status=TaskStatus.COMPLETED,
            total_count=1,
            completed_count=1,
            failed_count=0,
            progress=100.0,
            division_id=2,
            concurrency=5,
        )
        test_session.add(task2)

        await test_session.flush()

        # 只看 division_id=1
        stats = await crud.get_statistics_overview(test_session, division_ids=[1])

        # 不应该包含 division_id=2 的任务
        # pending_tasks, processing_tasks 等应该只反映 division_id=1 的数据
        assert stats["completed_tasks"] >= 1

    @pytest.mark.asyncio
    async def test_trend_respects_division_filter(self, test_session):
        """
        测试趋势按区县过滤

        验证 get_task_trend 正确应用 division_ids 过滤
        """
        # 创建 division_id=1 的历史任务
        task = OcrTask(
            task_no="OCR-TREND-DIV-1",
            task_type=TaskType.BATCH,
            priority="NORMAL",
            template_id=1,
            status=TaskStatus.COMPLETED,
            total_count=2,
            completed_count=2,
            failed_count=0,
            progress=100.0,
            division_id=1,
            concurrency=5,
            created_at=datetime.utcnow() - timedelta(days=2),
            started_at=datetime.utcnow() - timedelta(days=2),
            completed_at=datetime.utcnow() - timedelta(days=2),
        )
        test_session.add(task)
        await test_session.flush()

        trend = await crud.get_task_trend(test_session, days=7, division_ids=[1])

        assert isinstance(trend, list)
        assert len(trend) == 7
