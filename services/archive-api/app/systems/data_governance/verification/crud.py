"""
Verification 验证任务 CRUD 操作
"""
from typing import Optional, List, Tuple
from datetime import datetime
from sqlmodel import Session, select

from app.systems.data_governance.archive.models import Archive
from .models import VerificationTask


def create_verification_task(
    *, session: Session, task_in: dict
) -> VerificationTask:
    """创建验证任务"""
    if task_in.get("division_id") is None:
        archive_id = task_in.get("archive_id")
        if archive_id is not None:
            archive = session.exec(
                select(Archive).where(
                    Archive.id == archive_id,
                    Archive.is_deleted.is_(False),
                )
            ).first()
            task_in["division_id"] = archive.division_id if archive else 0
        else:
            task_in["division_id"] = 0
    task = VerificationTask(**task_in)
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


def get_verification_task(*, session: Session, task_id: int) -> Optional[VerificationTask]:
    """获取验证任务"""
    statement = select(VerificationTask).where(
        VerificationTask.id == task_id,
        VerificationTask.is_deleted.is_(False),
    )
    return session.exec(statement).first()


def get_verification_tasks(
    *,
    session: Session,
    skip: int = 0,
    limit: int = 20,
    status: Optional[str] = None,
    division_id: Optional[int] = None,
) -> Tuple[List[VerificationTask], int]:
    """获取验证任务列表"""
    statement = select(VerificationTask).where(VerificationTask.is_deleted.is_(False))

    if status:
        statement = statement.where(VerificationTask.status == status)

    # 计数
    count_statement = select(VerificationTask).where(
        VerificationTask.is_deleted.is_(False)
    )
    if status:
        count_statement = count_statement.where(VerificationTask.status == status)
    total = len(session.exec(count_statement).all())

    # 分页
    statement = statement.order_by(VerificationTask.created_at.desc()).offset(skip).limit(limit)
    tasks = list(session.exec(statement).all())

    return tasks, total


def update_verification_task(
    *, session: Session, task: VerificationTask, task_in: dict
) -> VerificationTask:
    """更新验证任务"""
    task.sqlmodel_update(task_in)
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


def delete_verification_task(*, session: Session, task_id: int) -> bool:
    """软删除验证任务"""
    task = get_verification_task(session=session, task_id=task_id)
    if task:
        now = datetime.now()
        task.is_deleted = True
        task.deleted_at = now
        task.updated_at = now
        session.add(task)
        session.commit()
        return True
    return False
