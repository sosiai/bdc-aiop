"""
Verification 验证任务 API 路由
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import Session

from app.core.deps import SessionDep
from . import crud, schemas

router = APIRouter(prefix="/dg/verification", tags=["Verification"])


@router.post("/tasks", response_model=schemas.VerificationTaskResponse)
async def create_task(
    task_in: schemas.VerificationTaskCreate,
    session: SessionDep,
):
    """创建验证任务"""
    task = crud.create_verification_task(
        session=session,
        task_in=task_in.model_dump(),
    )
    return task


@router.get("/tasks", response_model=schemas.VerificationQueueResponse)
async def list_tasks(
    session: SessionDep,
    page: int = 1,
    page_size: int = 20,
    status: Optional[str] = None,
):
    """获取验证任务队列"""
    skip = (page - 1) * page_size
    tasks, total = crud.get_verification_tasks(
        session=session,
        skip=skip,
        limit=page_size,
        status=status,
    )

    total_pages = (total + page_size - 1) // page_size if total > 0 else 1

    return schemas.VerificationQueueResponse(
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        items=tasks,
    )


@router.get("/tasks/{task_id}", response_model=schemas.VerificationTaskResponse)
async def get_task(task_id: int, session: SessionDep):
    """获取单个验证任务"""
    task = crud.get_verification_task(session=session, task_id=task_id)
    if not task:
        raise HTTPException(status_code=404, detail="验证任务不存在")
    return task


@router.patch("/tasks/{task_id}", response_model=schemas.VerificationTaskResponse)
async def update_task(
    task_id: int,
    task_in: schemas.VerificationTaskUpdate,
    session: SessionDep,
):
    """更新验证任务（如校验通过/拒绝）"""
    task = crud.get_verification_task(session=session, task_id=task_id)
    if not task:
        raise HTTPException(status_code=404, detail="验证任务不存在")

    task = crud.update_verification_task(
        session=session,
        task=task,
        task_in=task_in.model_dump(exclude_unset=True),
    )
    return task


@router.delete("/tasks/{task_id}")
async def delete_task(task_id: int, session: SessionDep):
    """删除验证任务"""
    success = crud.delete_verification_task(session=session, task_id=task_id)
    if not success:
        raise HTTPException(status_code=404, detail="验证任务不存在")
    return {"success": True}
