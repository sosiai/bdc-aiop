"""
用户管理模块 - API 路由

提供用户管理相关接口
路由前缀: /api/v1/users
"""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status
from sqlmodel import Session

from app.api.deps import CurrentUser, SessionDep
from app.platform.auth.models import PlatformUser
from app.platform.user import crud
from app.platform.user.schemas import (
    BatchUserDelete,
    BatchUserStatusUpdate,
    UserCreate,
    UserListResponse,
    UserPasswordUpdate,
    UserResponse,
    UserUpdate,
    UserWithDivisionsResponse,
)

router = APIRouter(prefix="/users", tags=["用户管理模块"])


# ============================================================================
# 用户 CRUD 路由
# ============================================================================

@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED, summary="创建用户")
def create_user(
    body: UserCreate,
    session: SessionDep,
    current_user: CurrentUser,
) -> PlatformUser:
    """
    创建新用户

    - 用户名唯一
    - 初始密码必填，最小8位
    """
    # 检查用户名是否已存在
    existing = crud.get_user_by_username(session=session, username=body.username)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在",
        )

    return crud.create_user(
        session=session,
        user_create=body.model_dump(),
    )


@router.get("", response_model=UserListResponse, summary="获取用户列表")
def get_users(
    session: SessionDep,
    current_user: CurrentUser,
    page: int = Query(default=1, ge=1, description="页码"),
    page_size: int = Query(default=20, ge=1, le=100, description="每页数量"),
    username: str | None = Query(default=None, description="用户名（模糊搜索）"),
    real_name: str | None = Query(default=None, description="真实姓名（模糊搜索）"),
    is_active: bool | None = Query(default=None, description="是否启用"),
) -> UserListResponse:
    """
    获取用户列表（分页）

    - 支持按用户名、真实姓名过滤
    - 支持按状态过滤
    """
    skip = (page - 1) * page_size
    users, total = crud.get_users(
        session=session,
        skip=skip,
        limit=page_size,
        username=username,
        real_name=real_name,
        is_active=is_active,
    )

    return UserListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[UserResponse.model_validate(u) for u in users],
    )


@router.get("/search", response_model=list[UserResponse], summary="搜索用户")
def search_users(
    session: SessionDep,
    current_user: CurrentUser,
    q: str = Query(..., min_length=1, description="搜索关键词"),
    limit: int = Query(default=10, ge=1, le=50, description="返回数量"),
) -> list[PlatformUser]:
    """
    搜索用户

    用于选择器等场景，匹配用户名或真实姓名
    """
    return crud.search_users(session=session, query=q, limit=limit)


@router.get("/{user_id}", response_model=UserWithDivisionsResponse, summary="获取用户详情")
def get_user(
    user_id: int,
    session: SessionDep,
    current_user: CurrentUser,
) -> UserWithDivisionsResponse:
    """获取用户详情（含区县和角色信息）"""
    user, divisions = crud.get_user_with_divisions(session=session, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )

    return UserWithDivisionsResponse(
        id=user.id,
        username=user.username,
        real_name=user.real_name,
        email=user.email,
        phone=user.phone,
        avatar_url=user.avatar_url,
        is_active=user.is_active,
        last_login_at=user.last_login_at,
        last_login_ip=user.last_login_ip,
        created_at=user.created_at,
        divisions=divisions,
    )


@router.put("/{user_id}", response_model=UserResponse, summary="更新用户")
def update_user(
    user_id: int,
    body: UserUpdate,
    session: SessionDep,
    current_user: CurrentUser,
) -> PlatformUser:
    """更新用户信息"""
    user = crud.get_user(session=session, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )

    return crud.update_user(
        session=session,
        user=user,
        user_update=body.model_dump(exclude_unset=True),
    )


@router.put("/{user_id}/password", summary="重置密码")
def reset_user_password(
    user_id: int,
    body: UserPasswordUpdate,
    session: SessionDep,
    current_user: CurrentUser,
) -> dict:
    """
    重置用户密码（管理员操作）

    不验证旧密码
    """
    user = crud.get_user(session=session, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )

    crud.update_user_password(session=session, user=user, new_password=body.password)
    return {"message": "密码重置成功"}


@router.delete("/{user_id}", summary="删除用户")
def delete_user(
    user_id: int,
    session: SessionDep,
    current_user: CurrentUser,
) -> dict:
    """删除用户"""
    # 防止删除自己
    if current_user.id == user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能删除当前登录用户",
        )

    success = crud.delete_user(session=session, user_id=user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )
    return {"message": "删除成功"}


# ============================================================================
# 批量操作路由
# ============================================================================

@router.post("/batch-status", summary="批量更新用户状态")
def batch_update_status(
    body: BatchUserStatusUpdate,
    session: SessionDep,
    current_user: CurrentUser,
) -> dict:
    """
    批量更新用户状态

    - 防止禁用当前登录用户
    """
    if current_user.id in body.user_ids and not body.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能禁用当前登录用户",
        )

    count = crud.batch_update_user_status(
        session=session,
        user_ids=body.user_ids,
        is_active=body.is_active,
    )
    return {"message": f"更新了 {count} 个用户的状态"}


@router.post("/batch-delete", summary="批量删除用户")
def batch_delete_users(
    body: BatchUserDelete,
    session: SessionDep,
    current_user: CurrentUser,
) -> dict:
    """
    批量删除用户

    - 防止删除当前登录用户
    """
    if current_user.id in body.user_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能删除当前登录用户",
        )

    count = crud.batch_delete_users(session=session, user_ids=body.user_ids)
    return {"message": f"删除了 {count} 个用户"}
