"""
用户管理模块 - CRUD 操作

提供用户的数据库操作，复用 auth 模块的 PlatformUser 模型
"""

from datetime import datetime, timezone
from typing import Optional

from sqlmodel import Session, select

from app.core.security import get_password_hash
from app.platform.auth.models import PlatformUser
from app.platform.rbac import crud as rbac_crud


def get_datetime_utc() -> datetime:
    """获取当前 UTC 时间"""
    return datetime.now(timezone.utc)


# ============================================================================
# User CRUD
# ============================================================================

def create_user(*, session: Session, user_create: dict) -> PlatformUser:
    """
    创建用户

    Args:
        session: 数据库会话
        user_create: 用户创建数据，包含 password 字段
    """
    password = user_create.pop("password")
    user_dict = user_create.copy()
    user_dict["hashed_password"] = get_password_hash(password)

    user = PlatformUser(**user_dict)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def get_user(*, session: Session, user_id: int) -> PlatformUser | None:
    """获取用户"""
    return session.get(PlatformUser, user_id)


def get_user_by_username(*, session: Session, username: str) -> PlatformUser | None:
    """根据用户名获取用户"""
    statement = select(PlatformUser).where(PlatformUser.username == username)
    return session.exec(statement).first()


def get_users(
    *,
    session: Session,
    skip: int = 0,
    limit: int = 100,
    username: str | None = None,
    real_name: str | None = None,
    is_active: bool | None = None,
) -> tuple[list[PlatformUser], int]:
    """
    获取用户列表（带分页和过滤）

    Returns:
        (users, total_count)
    """
    statement = select(PlatformUser)

    # 应用过滤条件
    if username:
        statement = statement.where(PlatformUser.username.contains(username))
    if real_name:
        statement = statement.where(PlatformUser.real_name.contains(real_name))
    if is_active is not None:
        statement = statement.where(PlatformUser.is_active == is_active)

    # 获取总数
    count_statement = select(PlatformUser)
    if username:
        count_statement = count_statement.where(PlatformUser.username.contains(username))
    if real_name:
        count_statement = count_statement.where(PlatformUser.real_name.contains(real_name))
    if is_active is not None:
        count_statement = count_statement.where(PlatformUser.is_active == is_active)
    total = len(session.exec(count_statement).all())

    # 分页
    statement = statement.offset(skip).limit(limit).order_by(PlatformUser.created_at.desc())
    users = list(session.exec(statement).all())

    return users, total


def update_user(
    *, session: Session, user: PlatformUser, user_update: dict
) -> PlatformUser:
    """
    更新用户信息

    Args:
        session: 数据库会话
        user: 现有用户对象
        user_update: 更新数据，不包含 password
    """
    user_data = user_update.copy()
    user_data.pop("password", None)  # 密码单独处理

    user.sqlmodel_update(user_data)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def update_user_password(
    *, session: Session, user: PlatformUser, new_password: str
) -> PlatformUser:
    """更新用户密码"""
    user.hashed_password = get_password_hash(new_password)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def delete_user(*, session: Session, user_id: int) -> bool:
    """删除用户"""
    user = session.get(PlatformUser, user_id)
    if user:
        session.delete(user)
        session.commit()
        return True
    return False


def batch_delete_users(*, session: Session, user_ids: list[int]) -> int:
    """
    批量删除用户

    Returns:
        删除的用户数量
    """
    statement = select(PlatformUser).where(PlatformUser.id.in_(user_ids))
    users = session.exec(statement).all()
    count = 0
    for user in users:
        session.delete(user)
        count += 1
    session.commit()
    return count


def batch_update_user_status(
    *, session: Session, user_ids: list[int], is_active: bool
) -> int:
    """
    批量更新用户状态

    Returns:
        更新的用户数量
    """
    statement = select(PlatformUser).where(PlatformUser.id.in_(user_ids))
    users = session.exec(statement).all()
    count = 0
    for user in users:
        user.is_active = is_active
        session.add(user)
        count += 1
    session.commit()
    return count


# ============================================================================
# 用户区县关联
# ============================================================================

def get_user_with_divisions(
    *, session: Session, user_id: int
) -> tuple[PlatformUser | None, list[dict]]:
    """
    获取用户及其区县信息

    Returns:
        (user, divisions_with_roles)
    """
    user = get_user(session=session, user_id=user_id)
    if not user:
        return None, []

    user_divisions = rbac_crud.get_user_divisions(session=session, user_id=user_id)

    divisions_with_roles = []
    for ud in user_divisions:
        division = rbac_crud.get_division(session=session, division_id=ud.division_id)
        role = rbac_crud.get_role(session=session, role_id=ud.role_id) if ud.role_id else None
        divisions_with_roles.append({
            "division_id": ud.division_id,
            "division_name": division.division_name if division else "",
            "role_id": ud.role_id,
            "role_name": role.role_name if role else None,
            "is_primary": ud.is_primary,
        })

    return user, divisions_with_roles


# ============================================================================
# 用户搜索
# ============================================================================

def search_users(
    *, session: Session, query: str, limit: int = 10
) -> list[PlatformUser]:
    """
    搜索用户（用于选择器等场景）

    Args:
        query: 搜索关键词（匹配用户名或真实姓名）
        limit: 返回数量限制
    """
    statement = select(PlatformUser).where(
        (PlatformUser.username.contains(query)) |
        (PlatformUser.real_name.contains(query))
    ).where(PlatformUser.is_active == True).limit(limit)

    return list(session.exec(statement).all())
