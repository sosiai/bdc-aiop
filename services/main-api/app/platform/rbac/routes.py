"""
RBAC 模块 - API 路由

提供角色、权限、区县等管理接口
路由前缀: /api/v1/rbac
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.api.deps import CurrentUser, SessionDep
from app.platform.rbac import crud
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
    UserRole,
)
from app.platform.rbac.schemas import (
    AssignDivisionsRequest,
    AssignPermissionsRequest,
    AssignRolesRequest,
    DivisionAssignItem,
    DivisionResponse,
    DivisionTreeResponse,
    PermissionGroupedResponse,
    PermissionResponse,
    RolePermissionsResponse,
    RoleResponse,
    RoleWithPermissionsResponse,
    UserDivisionResponse,
    UserPermissionsResponse,
    UserDivisionWithRoleResponse,
    UserRolesResponse,
)

router = APIRouter(prefix="/rbac", tags=["RBAC权限模块"])


# ============================================================================
# Division (区县) 路由
# ============================================================================

@router.post("/divisions", response_model=DivisionResponse, summary="创建区县")
def create_division(
    body: DivisionCreate,
    session: SessionDep,
    current_user: CurrentUser,
) -> Division:
    """创建新区县"""
    # 检查编码是否已存在
    existing = crud.get_division_by_code(session=session, division_code=body.division_code)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="区县编码已存在",
        )
    return crud.create_division(session=session, division_in=body)


@router.get("/divisions", response_model=list[DivisionResponse], summary="获取区县列表")
def get_divisions(
    session: SessionDep,
    current_user: CurrentUser,
    skip: int = 0,
    limit: int = 100,
    parent_id: int | None = None,
) -> list[Division]:
    """获取区县列表"""
    return crud.get_divisions(
        session=session, skip=skip, limit=limit, parent_id=parent_id
    )


@router.get("/divisions/tree", response_model=list[DivisionTreeResponse], summary="获取区县树")
def get_division_tree(
    session: SessionDep,
    current_user: CurrentUser,
) -> list[Division]:
    """获取区县树形结构"""
    all_divisions = crud.get_active_divisions(session=session)

    # 构建树形结构
    division_map = {d.id: d for d in all_divisions if d.id}
    roots = []

    for d in all_divisions:
        if d.parent_id is None or d.parent_id not in division_map:
            roots.append(d)

    return roots


@router.get("/divisions/{division_id}", response_model=DivisionResponse, summary="获取区县详情")
def get_division(
    division_id: int,
    session: SessionDep,
    current_user: CurrentUser,
) -> Division:
    """获取区县详情"""
    division = crud.get_division(session=session, division_id=division_id)
    if not division:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="区县不存在",
        )
    return division


@router.put("/divisions/{division_id}", response_model=DivisionResponse, summary="更新区县")
def update_division(
    division_id: int,
    body: DivisionUpdate,
    session: SessionDep,
    current_user: CurrentUser,
) -> Division:
    """更新区县信息"""
    division = crud.get_division(session=session, division_id=division_id)
    if not division:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="区县不存在",
        )
    return crud.update_division(session=session, division=division, division_in=body)


@router.delete("/divisions/{division_id}", summary="删除区县")
def delete_division(
    division_id: int,
    session: SessionDep,
    current_user: CurrentUser,
) -> dict:
    """删除区县"""
    success = crud.delete_division(session=session, division_id=division_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="区县不存在",
        )
    return {"message": "删除成功"}


# ============================================================================
# Role (角色) 路由
# ============================================================================

@router.post("/roles", response_model=RoleResponse, summary="创建角色")
def create_role(
    body: RoleCreate,
    session: SessionDep,
    current_user: CurrentUser,
) -> Role:
    """创建新角色"""
    # 检查编码是否已存在
    existing = crud.get_role_by_code(session=session, role_code=body.role_code)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="角色编码已存在",
        )
    return crud.create_role(session=session, role_in=body)


@router.get("/roles", response_model=list[RoleResponse], summary="获取角色列表")
def get_roles(
    session: SessionDep,
    current_user: CurrentUser,
    skip: int = 0,
    limit: int = 100,
) -> list[Role]:
    """获取角色列表"""
    return crud.get_roles(session=session, skip=skip, limit=limit)


@router.get("/roles/{role_id}", response_model=RoleWithPermissionsResponse, summary="获取角色详情")
def get_role(
    role_id: int,
    session: SessionDep,
    current_user: CurrentUser,
) -> RoleWithPermissionsResponse:
    """获取角色详情（含权限列表）"""
    role = crud.get_role(session=session, role_id=role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="角色不存在",
        )
    permissions = crud.get_role_permissions(session=session, role_id=role_id)
    return RoleWithPermissionsResponse(
        id=role.id,
        role_code=role.role_code,
        role_name=role.role_name,
        description=role.description,
        is_system=role.is_system,
        created_at=role.created_at,
        permissions=[PermissionResponse.model_validate(p) for p in permissions],
    )


@router.put("/roles/{role_id}", response_model=RoleResponse, summary="更新角色")
def update_role(
    role_id: int,
    body: RoleUpdate,
    session: SessionDep,
    current_user: CurrentUser,
) -> Role:
    """更新角色信息"""
    role = crud.get_role(session=session, role_id=role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="角色不存在",
        )
    if role.is_system:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="系统内置角色不能修改",
        )
    return crud.update_role(session=session, role=role, role_in=body)


@router.delete("/roles/{role_id}", summary="删除角色")
def delete_role(
    role_id: int,
    session: SessionDep,
    current_user: CurrentUser,
) -> dict:
    """删除角色"""
    role = crud.get_role(session=session, role_id=role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="角色不存在",
        )
    if role.is_system:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="系统内置角色不能删除",
        )
    success = crud.delete_role(session=session, role_id=role_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="角色不存在",
        )
    return {"message": "删除成功"}


@router.get("/roles/{role_id}/permissions", response_model=RolePermissionsResponse, summary="获取角色权限")
def get_role_permissions(
    role_id: int,
    session: SessionDep,
    current_user: CurrentUser,
) -> RolePermissionsResponse:
    """获取角色的权限列表"""
    role = crud.get_role(session=session, role_id=role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="角色不存在",
        )
    permissions = crud.get_role_permissions(session=session, role_id=role_id)
    return RolePermissionsResponse(
        role_id=role_id,
        permissions=[PermissionResponse.model_validate(p) for p in permissions],
    )


@router.post("/roles/{role_id}/permissions", response_model=RolePermissionsResponse, summary="分配权限")
def assign_permissions(
    role_id: int,
    body: AssignPermissionsRequest,
    session: SessionDep,
    current_user: CurrentUser,
) -> RolePermissionsResponse:
    """为角色分配权限（覆盖模式）"""
    role = crud.get_role(session=session, role_id=role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="角色不存在",
        )
    if role.is_system:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="系统内置角色不能修改权限",
        )

    # 验证权限ID是否存在
    valid_permission_ids = []
    for perm_id in body.permission_ids:
        perm = crud.get_permission(session=session, permission_id=perm_id)
        if perm:
            valid_permission_ids.append(perm_id)

    crud.assign_permissions_to_role(
        session=session, role_id=role_id, permission_ids=valid_permission_ids
    )

    permissions = crud.get_role_permissions(session=session, role_id=role_id)
    return RolePermissionsResponse(
        role_id=role_id,
        permissions=[PermissionResponse.model_validate(p) for p in permissions],
    )


# ============================================================================
# Permission (权限) 路由
# ============================================================================

@router.post("/permissions", response_model=PermissionResponse, summary="创建权限")
def create_permission(
    body: PermissionCreate,
    session: SessionDep,
    current_user: CurrentUser,
) -> Permission:
    """创建新权限"""
    # 检查编码是否已存在
    existing = crud.get_permission_by_code(session=session, perm_code=body.perm_code)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="权限编码已存在",
        )
    return crud.create_permission(session=session, permission_in=body)


@router.get("/permissions", response_model=list[PermissionResponse], summary="获取权限列表")
def get_permissions(
    session: SessionDep,
    current_user: CurrentUser,
    skip: int = 0,
    limit: int = 100,
) -> list[Permission]:
    """获取权限列表"""
    return crud.get_permissions(session=session, skip=skip, limit=limit)


@router.get("/permissions/grouped", response_model=list[PermissionGroupedResponse], summary="获取分组权限")
def get_permissions_grouped(
    session: SessionDep,
    current_user: CurrentUser,
) -> list[PermissionGroupedResponse]:
    """获取按资源类型分组的权限列表"""
    all_permissions = crud.get_all_permissions(session=session)

    # 按资源类型分组
    grouped: dict[str, list[Permission]] = {}
    for perm in all_permissions:
        if perm.resource_type not in grouped:
            grouped[perm.resource_type] = []
        grouped[perm.resource_type].append(perm)

    result = []
    for resource_type, perms in grouped.items():
        actions = list(set(p.action for p in perms))
        result.append(PermissionGroupedResponse(
            resource_type=resource_type,
            actions=actions,
            permissions=[PermissionResponse.model_validate(p) for p in perms],
        ))

    return result


@router.get("/permissions/{permission_id}", response_model=PermissionResponse, summary="获取权限详情")
def get_permission(
    permission_id: int,
    session: SessionDep,
    current_user: CurrentUser,
) -> Permission:
    """获取权限详情"""
    permission = crud.get_permission(session=session, permission_id=permission_id)
    if not permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="权限不存在",
        )
    return permission


@router.put("/permissions/{permission_id}", response_model=PermissionResponse, summary="更新权限")
def update_permission(
    permission_id: int,
    body: PermissionUpdate,
    session: SessionDep,
    current_user: CurrentUser,
) -> Permission:
    """更新权限信息"""
    permission = crud.get_permission(session=session, permission_id=permission_id)
    if not permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="权限不存在",
        )
    return crud.update_permission(
        session=session, permission=permission, permission_in=body
    )


@router.delete("/permissions/{permission_id}", summary="删除权限")
def delete_permission(
    permission_id: int,
    session: SessionDep,
    current_user: CurrentUser,
) -> dict:
    """删除权限"""
    success = crud.delete_permission(session=session, permission_id=permission_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="权限不存在",
        )
    return {"message": "删除成功"}


# ============================================================================
# UserDivision (用户区县) 路由
# ============================================================================

@router.get("/users/{user_id}/divisions", response_model=list[UserDivisionResponse], summary="获取用户区县")
def get_user_divisions(
    user_id: int,
    session: SessionDep,
    current_user: CurrentUser,
) -> list[UserDivision]:
    """获取用户的区县列表"""
    return crud.get_user_divisions(session=session, user_id=user_id)


@router.post("/users/{user_id}/divisions", response_model=list[UserDivisionResponse], summary="分配区县")
def assign_user_divisions(
    user_id: int,
    body: list[DivisionAssignItem],
    session: SessionDep,
    current_user: CurrentUser,
) -> list[UserDivision]:
    """为用户分配区县（覆盖模式）"""
    divisions_create = [
        UserDivisionCreate(
            user_id=user_id,
            division_id=d.division_id,
            role_id=d.role_id,
            is_primary=d.is_primary,
        )
        for d in body
    ]
    return crud.assign_user_divisions(session=session, user_id=user_id, divisions=divisions_create)


# ============================================================================
# 用户权限查询
# ============================================================================

@router.get("/users/{user_id}/permissions", response_model=UserPermissionsResponse, summary="获取用户权限")
def get_user_permissions(
    user_id: int,
    session: SessionDep,
    current_user: CurrentUser,
) -> UserPermissionsResponse:
    """获取用户的完整权限信息"""
    roles, permissions = crud.get_user_roles_and_permissions(session=session, user_id=user_id)
    user_divisions = crud.get_user_divisions(session=session, user_id=user_id)

    # 获取区县和角色详情
    divisions_with_role = []
    for ud in user_divisions:
        division = crud.get_division(session=session, division_id=ud.division_id)
        role = crud.get_role(session=session, role_id=ud.role_id) if ud.role_id else None
        divisions_with_role.append(UserDivisionWithRoleResponse(
            id=ud.id,
            division_id=ud.division_id,
            division_name=division.division_name if division else "",
            role_id=ud.role_id,
            role_name=role.role_name if role else None,
            is_primary=ud.is_primary,
        ))

    return UserPermissionsResponse(
        user_id=user_id,
        divisions=divisions_with_role,
        roles=[RoleResponse.model_validate(r) for r in roles],
        permissions=[PermissionResponse.model_validate(p) for p in permissions],
    )


# ============================================================================
# UserRole (用户角色) 路由
# ============================================================================

@router.get("/users/{user_id}/roles", response_model=UserRolesResponse, summary="获取用户角色")
def get_user_roles(
    user_id: int,
    session: SessionDep,
    current_user: CurrentUser,
) -> UserRolesResponse:
    """获取用户直接分配的角色列表"""
    roles = crud.get_user_roles(session=session, user_id=user_id)
    return UserRolesResponse(
        user_id=user_id,
        roles=[RoleResponse.model_validate(r) for r in roles],
    )


@router.post("/users/{user_id}/roles", response_model=UserRolesResponse, summary="分配角色")
def assign_roles(
    user_id: int,
    body: AssignRolesRequest,
    session: SessionDep,
    current_user: CurrentUser,
) -> UserRolesResponse:
    """为用户分配角色（覆盖模式，直接角色关联）"""
    # 验证所有角色ID存在
    valid_role_ids = []
    for role_id in body.role_ids:
        role = crud.get_role(session=session, role_id=role_id)
        if role:
            valid_role_ids.append(role_id)

    crud.assign_roles_to_user(session=session, user_id=user_id, role_ids=valid_role_ids)

    roles = crud.get_user_roles(session=session, user_id=user_id)
    return UserRolesResponse(
        user_id=user_id,
        roles=[RoleResponse.model_validate(r) for r in roles],
    )
