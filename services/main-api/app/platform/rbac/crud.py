"""
RBAC 模块 - CRUD 操作

提供角色、权限、区县等的数据库操作
"""

from typing import Optional

from sqlmodel import Session, select

from app.platform.rbac.models import (
    Division,
    DivisionCreate,
    DivisionUpdate,
    Permission,
    PermissionCreate,
    PermissionUpdate,
    Role,
    RoleCreate,
    RolePermission,
    RoleUpdate,
    UserDivision,
    UserDivisionCreate,
)


# ============================================================================
# Division (区县) CRUD
# ============================================================================

def create_division(*, session: Session, division_in: DivisionCreate) -> Division:
    """创建区县"""
    division = Division.model_validate(division_in)
    session.add(division)
    session.commit()
    session.refresh(division)
    return division


def get_division(*, session: Session, division_id: int) -> Division | None:
    """获取区县"""
    return session.get(Division, division_id)


def get_division_by_code(*, session: Session, division_code: str) -> Division | None:
    """根据编码获取区县"""
    statement = select(Division).where(Division.division_code == division_code)
    return session.exec(statement).first()


def get_divisions(
    *,
    session: Session,
    skip: int = 0,
    limit: int = 100,
    parent_id: int | None = None,
) -> list[Division]:
    """获取区县列表"""
    statement = select(Division)
    if parent_id is not None:
        statement = statement.where(Division.parent_id == parent_id)
    statement = statement.offset(skip).limit(limit)
    return list(session.exec(statement).all())


def get_active_divisions(*, session: Session) -> list[Division]:
    """获取所有启用的区县"""
    statement = select(Division).where(Division.is_active == True).order_by(Division.sort_order)
    return list(session.exec(statement).all())


def get_division_tree(*, session: Session) -> list[Division]:
    """获取区县树"""
    return get_active_divisions(session=session)


def update_division(
    *, session: Session, division: Division, division_in: DivisionUpdate
) -> Division:
    """更新区县"""
    division_data = division_in.model_dump(exclude_unset=True)
    division.sqlmodel_update(division_data)
    session.add(division)
    session.commit()
    session.refresh(division)
    return division


def delete_division(*, session: Session, division_id: int) -> bool:
    """删除区县"""
    division = session.get(Division, division_id)
    if division:
        session.delete(division)
        session.commit()
        return True
    return False


# ============================================================================
# Role (角色) CRUD
# ============================================================================

def create_role(*, session: Session, role_in: RoleCreate) -> Role:
    """创建角色"""
    role = Role.model_validate(role_in)
    session.add(role)
    session.commit()
    session.refresh(role)
    return role


def get_role(*, session: Session, role_id: int) -> Role | None:
    """获取角色"""
    return session.get(Role, role_id)


def get_role_by_code(*, session: Session, role_code: str) -> Role | None:
    """根据编码获取角色"""
    statement = select(Role).where(Role.role_code == role_code)
    return session.exec(statement).first()


def get_roles(
    *, session: Session, skip: int = 0, limit: int = 100
) -> list[Role]:
    """获取角色列表"""
    statement = select(Role).offset(skip).limit(limit)
    return list(session.exec(statement).all())


def get_all_roles(*, session: Session) -> list[Role]:
    """获取所有角色"""
    statement = select(Role)
    return list(session.exec(statement).all())


def update_role(*, session: Session, role: Role, role_in: RoleUpdate) -> Role:
    """更新角色"""
    role_data = role_in.model_dump(exclude_unset=True)
    role.sqlmodel_update(role_data)
    session.add(role)
    session.commit()
    session.refresh(role)
    return role


def delete_role(*, session: Session, role_id: int) -> bool:
    """删除角色"""
    role = session.get(Role, role_id)
    if role:
        session.delete(role)
        session.commit()
        return True
    return False


# ============================================================================
# Permission (权限) CRUD
# ============================================================================

def create_permission(*, session: Session, permission_in: PermissionCreate) -> Permission:
    """创建权限"""
    permission = Permission.model_validate(permission_in)
    session.add(permission)
    session.commit()
    session.refresh(permission)
    return permission


def get_permission(*, session: Session, permission_id: int) -> Permission | None:
    """获取权限"""
    return session.get(Permission, permission_id)


def get_permission_by_code(*, session: Session, perm_code: str) -> Permission | None:
    """根据编码获取权限"""
    statement = select(Permission).where(Permission.perm_code == perm_code)
    return session.exec(statement).first()


def get_permissions(
    *, session: Session, skip: int = 0, limit: int = 100
) -> list[Permission]:
    """获取权限列表"""
    statement = select(Permission).offset(skip).limit(limit)
    return list(session.exec(statement).all())


def get_permissions_by_resource_type(
    *, session: Session, resource_type: str
) -> list[Permission]:
    """根据资源类型获取权限"""
    statement = select(Permission).where(Permission.resource_type == resource_type)
    return list(session.exec(statement).all())


def get_all_permissions(*, session: Session) -> list[Permission]:
    """获取所有权限"""
    statement = select(Permission)
    return list(session.exec(statement).all())


def update_permission(
    *, session: Session, permission: Permission, permission_in: PermissionUpdate
) -> Permission:
    """更新权限"""
    permission_data = permission_in.model_dump(exclude_unset=True)
    permission.sqlmodel_update(permission_data)
    session.add(permission)
    session.commit()
    session.refresh(permission)
    return permission


def delete_permission(*, session: Session, permission_id: int) -> bool:
    """删除权限"""
    permission = session.get(Permission, permission_id)
    if permission:
        session.delete(permission)
        session.commit()
        return True
    return False


# ============================================================================
# RolePermission (角色权限关联) CRUD
# ============================================================================

def assign_permissions_to_role(
    *, session: Session, role_id: int, permission_ids: list[int]
) -> list[RolePermission]:
    """为角色分配权限（覆盖模式）"""
    # 删除现有关联
    statement = select(RolePermission).where(RolePermission.role_id == role_id)
    existing = session.exec(statement).all()
    for item in existing:
        session.delete(item)

    # 创建新关联
    role_permissions = []
    for perm_id in permission_ids:
        rp = RolePermission(role_id=role_id, permission_id=perm_id)
        session.add(rp)
        role_permissions.append(rp)

    session.commit()
    for rp in role_permissions:
        session.refresh(rp)
    return role_permissions


def add_permission_to_role(
    *, session: Session, role_id: int, permission_id: int
) -> RolePermission:
    """为角色添加单个权限"""
    # 检查是否已存在
    statement = select(RolePermission).where(
        RolePermission.role_id == role_id,
        RolePermission.permission_id == permission_id
    )
    existing = session.exec(statement).first()
    if existing:
        return existing

    rp = RolePermission(role_id=role_id, permission_id=permission_id)
    session.add(rp)
    session.commit()
    session.refresh(rp)
    return rp


def remove_permission_from_role(
    *, session: Session, role_id: int, permission_id: int
) -> bool:
    """从角色移除权限"""
    statement = select(RolePermission).where(
        RolePermission.role_id == role_id,
        RolePermission.permission_id == permission_id
    )
    rp = session.exec(statement).first()
    if rp:
        session.delete(rp)
        session.commit()
        return True
    return False


def get_role_permissions(*, session: Session, role_id: int) -> list[Permission]:
    """获取角色的所有权限"""
    statement = select(Permission).join(
        RolePermission, RolePermission.permission_id == Permission.id
    ).where(RolePermission.role_id == role_id)
    return list(session.exec(statement).all())


def get_user_permissions_by_roles(
    *, session: Session, role_ids: list[int]
) -> list[Permission]:
    """根据角色列表获取用户的所有权限"""
    if not role_ids:
        return []
    statement = select(Permission).join(
        RolePermission, RolePermission.permission_id == Permission.id
    ).where(RolePermission.role_id.in_(role_ids))
    return list(session.exec(statement).all())


# ============================================================================
# UserDivision (用户区县关联) CRUD
# ============================================================================

def create_user_division(
    *, session: Session, user_division_in: UserDivisionCreate
) -> UserDivision:
    """创建用户区县关联"""
    user_division = UserDivision.model_validate(user_division_in)
    session.add(user_division)
    session.commit()
    session.refresh(user_division)
    return user_division


def get_user_divisions(
    *, session: Session, user_id: int
) -> list[UserDivision]:
    """获取用户的区县列表"""
    statement = select(UserDivision).where(UserDivision.user_id == user_id)
    return list(session.exec(statement).all())


def get_user_primary_division(
    *, session: Session, user_id: int
) -> UserDivision | None:
    """获取用户的主区县"""
    statement = select(UserDivision).where(
        UserDivision.user_id == user_id,
        UserDivision.is_primary == True
    )
    return session.exec(statement).first()


def get_user_division_by_division_id(
    *, session: Session, user_id: int, division_id: int
) -> UserDivision | None:
    """获取用户在指定区县的关联"""
    statement = select(UserDivision).where(
        UserDivision.user_id == user_id,
        UserDivision.division_id == division_id
    )
    return session.exec(statement).first()


def assign_user_divisions(
    *, session: Session, user_id: int, divisions: list[UserDivisionCreate]
) -> list[UserDivision]:
    """为用户分配区县（覆盖模式）"""
    # 删除现有关联
    statement = select(UserDivision).where(UserDivision.user_id == user_id)
    existing = session.exec(statement).all()
    for item in existing:
        session.delete(item)

    # 如果设置了主区县，确保只有一个
    has_primary = any(d.is_primary for d in divisions)
    if has_primary:
        for d in divisions:
            if not d.is_primary:
                # 如果已有主区县，其他都不是主区县
                d.is_primary = False

    # 创建新关联
    user_divisions = []
    for ud in divisions:
        user_div = UserDivision.model_validate(ud)
        session.add(user_div)
        user_divisions.append(user_div)

    session.commit()
    for ud in user_divisions:
        session.refresh(ud)
    return user_divisions


def delete_user_division(*, session: Session, user_division_id: int) -> bool:
    """删除用户区县关联"""
    user_division = session.get(UserDivision, user_division_id)
    if user_division:
        session.delete(user_division)
        session.commit()
        return True
    return False


# ============================================================================
# 组合查询
# ============================================================================

def get_user_roles_and_permissions(
    *, session: Session, user_id: int
) -> tuple[list[Role], list[Permission]]:
    """获取用户的角色和权限"""
    # 获取用户的区县
    user_divisions = get_user_divisions(session=session, user_id=user_id)

    # 收集所有角色ID
    role_ids = [ud.role_id for ud in user_divisions if ud.role_id]
    role_ids = list(set(role_ids))  # 去重

    # 获取角色列表
    roles = []
    for rid in role_ids:
        role = session.get(Role, rid)
        if role:
            roles.append(role)

    # 获取权限列表
    permissions = get_user_permissions_by_roles(session=session, role_ids=role_ids)

    return roles, permissions
