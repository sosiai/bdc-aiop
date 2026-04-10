"""
Verification 验证任务 CRUD 操作
"""
from typing import Optional, List, Tuple
from sqlmodel import Session, select

from .models import VerificationTask


def create_verification_task(
    *, session: Session, task_in: dict
) -> VerificationTask:
    """创建验证任务"""
    task = VerificationTask(**task_in)
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


def get_verification_task(*, session: Session, task_id: int) -> Optional[VerificationTask]:
    """获取验证任务"""
    return session.get(VerificationTask, task_id)


def get_verification_tasks(
    *,
    session: Session,
    skip: int = 0,
    limit: int = 20,
    status: Optional[str] = None,
    division_id: Optional[int] = None,
) -> Tuple[List[VerificationTask], int]:
    """获取验证任务列表"""
    statement = select(VerificationTask)

    if status:
        statement = statement.where(VerificationTask.status == status)

    # 计数
    count_statement = select(VerificationTask)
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
    """删除验证任务"""
    task = session.get(VerificationTask, task_id)
    if task:
        session.delete(task)
        session.commit()
        return True
    return False
