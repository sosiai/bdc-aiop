"""
OCR API 定时调度任务

使用 asyncio 后台循环实现，不依赖额外调度库。
通过 ENABLE_SCHEDULER=true 环境变量开启。
"""

import asyncio
import logging
from datetime import datetime, timedelta, timezone

from app.core.config import settings
from app.core.db import get_db_session

logger = logging.getLogger(__name__)


async def _run_lookup_cycle() -> None:
    """触发一轮标准值回查（处理 lookup_status=pending 的 OcrResult）"""
    from sqlalchemy import select
    from app import crud
    from app.models import OcrResult

    try:
        async with get_db_session() as session:
            result = await session.execute(
                select(OcrResult)
                .where(OcrResult.lookup_status == "pending")
                .limit(50)
            )
            pending = result.scalars().all()

            if not pending:
                return

            for ocr_result in pending:
                try:
                    await crud.run_lookup_for_result(session, ocr_result.id)
                except Exception as e:
                    logger.warning(f"Scheduler lookup 失败: result_id={ocr_result.id}, error={e}")

            logger.info(f"Scheduler: 完成 {len(pending)} 条标准值回查")
    except Exception as e:
        logger.error(f"Scheduler lookup cycle 异常: {e}", exc_info=True)


async def _run_ori_fill_cycle() -> None:
    """触发一轮 ori_field_value 回填（对有 ori_field_value 的字段重算 is_same）"""
    from sqlalchemy import select, and_
    from app.models import OcrResultField
    from app.services.ori_field_value_service import compute_is_same

    try:
        async with get_db_session() as session:
            result = await session.execute(
                select(OcrResultField)
                .where(
                    and_(
                        OcrResultField.ori_field_value.isnot(None),
                        OcrResultField.ori_field_value != "",
                        OcrResultField.is_same == 0,
                    )
                )
                .limit(200)
            )
            fields = result.scalars().all()

            if not fields:
                return

            for f in fields:
                f.is_same = compute_is_same(
                    field_name=f.field_key or "",
                    ocr_value=f.field_value,
                    ori_value=f.ori_field_value,
                )
            await session.flush()
            logger.info(f"Scheduler: 完成 {len(fields)} 条 is_same 回填")
    except Exception as e:
        logger.error(f"Scheduler ori_fill cycle 异常: {e}", exc_info=True)


async def _run_stale_subtask_check() -> None:
    """检查超时 PROCESSING 子任务，标记为 FAILED"""
    from sqlalchemy import select, and_
    from app.models import OcrSubtask, SubtaskStatus

    timeout_minutes = 60
    cutoff = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(minutes=timeout_minutes)

    try:
        async with get_db_session() as session:
            result = await session.execute(
                select(OcrSubtask)
                .where(
                    and_(
                        OcrSubtask.status == SubtaskStatus.PROCESSING,
                        OcrSubtask.started_at.isnot(None),
                        OcrSubtask.started_at < cutoff,
                    )
                )
                .limit(20)
            )
            stale = result.scalars().all()

            if not stale:
                return

            for st in stale:
                st.status = SubtaskStatus.FAILED
                st.error_message = f"超时未完成（>{timeout_minutes}分钟）"
            await session.flush()
            logger.warning(f"Scheduler: 标记 {len(stale)} 个超时子任务为 FAILED")
    except Exception as e:
        logger.error(f"Scheduler stale_check 异常: {e}", exc_info=True)


async def periodic_loop(coro_fn, interval_seconds: int, name: str) -> None:
    """通用周期循环，启动后每隔 interval_seconds 执行一次 coro_fn"""
    logger.info(f"Scheduler [{name}]: 启动，间隔 {interval_seconds}s")
    while True:
        await asyncio.sleep(interval_seconds)
        try:
            await coro_fn()
        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.error(f"Scheduler [{name}] 执行异常: {e}", exc_info=True)


_scheduler_tasks: list[asyncio.Task] = []


def start_scheduler() -> None:
    """启动所有调度后台任务（在 lifespan 内调用）"""
    lookup_interval = settings.LOOKUP_SCHEDULE_INTERVAL_MINUTES * 60
    fill_interval = settings.ORI_FILL_SCHEDULE_INTERVAL_MINUTES * 60

    _scheduler_tasks.append(
        asyncio.create_task(
            periodic_loop(_run_lookup_cycle, lookup_interval, "lookup"),
            name="scheduler-lookup",
        )
    )
    _scheduler_tasks.append(
        asyncio.create_task(
            periodic_loop(_run_ori_fill_cycle, fill_interval, "ori_fill"),
            name="scheduler-ori-fill",
        )
    )
    _scheduler_tasks.append(
        asyncio.create_task(
            periodic_loop(_run_stale_subtask_check, 1800, "stale_check"),
            name="scheduler-stale-check",
        )
    )
    logger.info(f"Scheduler: 已启动 {len(_scheduler_tasks)} 个后台任务")


def stop_scheduler() -> None:
    """取消所有调度后台任务"""
    for task in _scheduler_tasks:
        task.cancel()
    _scheduler_tasks.clear()
    logger.info("Scheduler: 所有任务已取消")
