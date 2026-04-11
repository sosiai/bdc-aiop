"""
菜单模块 - API 路由

提供菜单管理相关接口
路由前缀: /api/v1/menus
"""

from fastapi import APIRouter, HTTPException, Query, status
from sqlmodel import Session

from app.api.deps import CurrentUser, SessionDep
from app.platform.menu import crud
from app.platform.menu.models import Menu, MenuCreate, MenuUpdate, RoleMenu
from app.platform.menu.schemas import (
    AssignMenusRequest,
    MenuResponse,
    MenuTreeResponse,
    RoleMenusResponse,
    UserMenusResponse,
)
from app.platform.rbac import crud as rbac_crud

router = APIRouter(prefix="/menus", tags=["菜单管理模块"])


def build_tree(menus: list[Menu], parent_id: int | None = None) -> list[MenuTreeResponse]:
    """构建菜单树"""
    tree = []
    for menu in menus:
        if menu.parent_id == parent_id:
            children = build_tree(menus, menu.id)
            menu_dict = MenuTreeResponse(
                id=menu.id,
                name=menu.name,
                code=menu.code,
                path=menu.path,
                component=menu.component,
                icon=menu.icon,
                order_num=menu.order_num,
                menu_type=menu.menu_type,
                parent_id=menu.parent_id,
                is_visible=menu.is_visible,
                is_cache=menu.is_cache,
                is_affix=menu.is_affix,
                description=menu.description,
                children=children,
            )
            tree.append(menu_dict)
    return tree


# ============================================================================
# 菜单 CRUD 路由
# ============================================================================

@router.post("", response_model=MenuResponse, status_code=status.HTTP_201_CREATED, summary="创建菜单")
def create_menu(
    body: MenuCreate,
    session: SessionDep,
    current_user: CurrentUser,
) -> Menu:
    """创建新菜单"""
    # 检查编码是否已存在
    existing = crud.get_menu_by_code(session=session, code=body.code)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="菜单编码已存在",
        )

    # 检查父菜单是否存在
    if body.parent_id:
        parent = crud.get_menu(session=session, menu_id=body.parent_id)
        if not parent:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="父菜单不存在",
            )

    return crud.create_menu(session=session, menu_in=body)


@router.get("", response_model=list[MenuResponse], summary="获取菜单列表")
def get_menus(
    session: SessionDep,
    current_user: CurrentUser,
    skip: int = 0,
    limit: int = 100,
    menu_type: str | None = None,
    is_visible: bool | None = None,
) -> list[Menu]:
    """获取菜单列表"""
    return crud.get_menus(
        session=session,
        skip=skip,
        limit=limit,
        menu_type=menu_type,
        is_visible=is_visible,
    )


@router.get("/tree", response_model=list[MenuTreeResponse], summary="获取菜单树")
def get_menu_tree(
    session: SessionDep,
    current_user: CurrentUser,
) -> list[MenuTreeResponse]:
    """获取菜单树形结构"""
    all_menus = crud.get_all_menus(session=session)
    return build_tree(all_menus)


@router.get("/all", response_model=list[MenuResponse], summary="获取所有菜单")
def get_all_menus(
    session: SessionDep,
    current_user: CurrentUser,
) -> list[Menu]:
    """获取所有菜单（不分页）"""
    return crud.get_all_menus(session=session)


@router.get("/visible", response_model=list[MenuResponse], summary="获取可见菜单")
def get_visible_menus(
    session: SessionDep,
    current_user: CurrentUser,
) -> list[Menu]:
    """获取所有可见菜单"""
    return crud.get_visible_menus(session=session)


@router.get("/{menu_id}", response_model=MenuResponse, summary="获取菜单详情")
def get_menu(
    menu_id: int,
    session: SessionDep,
    current_user: CurrentUser,
) -> Menu:
    """获取菜单详情"""
    menu = crud.get_menu(session=session, menu_id=menu_id)
    if not menu:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="菜单不存在",
        )
    return menu


@router.put("/{menu_id}", response_model=MenuResponse, summary="更新菜单")
def update_menu(
    menu_id: int,
    body: MenuUpdate,
    session: SessionDep,
    current_user: CurrentUser,
) -> Menu:
    """更新菜单信息"""
    menu = crud.get_menu(session=session, menu_id=menu_id)
    if not menu:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="菜单不存在",
        )

    # 检查编码唯一性（如果更改了编码）
    if body.code and body.code != menu.code:
        existing = crud.get_menu_by_code(session=session, code=body.code)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="菜单编码已存在",
            )

    # 检查父菜单是否存在（如果更改了父菜单）
    if body.parent_id is not None and body.parent_id != menu.parent_id:
        if body.parent_id:
            parent = crud.get_menu(session=session, menu_id=body.parent_id)
            if not parent:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="父菜单不存在",
                )
        # 防止将自己设为父菜单
        if body.parent_id == menu_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="不能将自己设为父菜单",
            )

    return crud.update_menu(session=session, menu=menu, menu_in=body)


@router.delete("/{menu_id}", summary="删除菜单")
def delete_menu(
    menu_id: int,
    session: SessionDep,
    current_user: CurrentUser,
) -> dict:
    """删除菜单"""
    # 检查是否有子菜单
    if crud.has_children(session=session, menu_id=menu_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="存在子菜单，请先删除子菜单",
        )

    success = crud.delete_menu(session=session, menu_id=menu_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="菜单不存在",
        )
    return {"message": "删除成功"}


# ============================================================================
# 角色菜单关联路由
# ============================================================================

@router.get("/roles/{role_id}", response_model=RoleMenusResponse, summary="获取角色菜单")
def get_role_menus(
    role_id: int,
    session: SessionDep,
    current_user: CurrentUser,
) -> RoleMenusResponse:
    """获取角色的菜单列表"""
    role = rbac_crud.get_role(session=session, role_id=role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="角色不存在",
        )

    menus = crud.get_role_menus(session=session, role_id=role_id)
    return RoleMenusResponse(
        role_id=role_id,
        menus=[MenuResponse.model_validate(m) for m in menus],
    )


@router.post("/roles/{role_id}", response_model=RoleMenusResponse, summary="分配菜单")
def assign_menus(
    role_id: int,
    body: AssignMenusRequest,
    session: SessionDep,
    current_user: CurrentUser,
) -> RoleMenusResponse:
    """为角色分配菜单（覆盖模式）"""
    role = rbac_crud.get_role(session=session, role_id=role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="角色不存在",
        )

    if role.is_system:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="系统内置角色不能修改菜单",
        )

    # 验证菜单ID是否存在
    valid_menu_ids = []
    for menu_id in body.menu_ids:
        menu = crud.get_menu(session=session, menu_id=menu_id)
        if menu:
            valid_menu_ids.append(menu_id)

    crud.assign_menus_to_role(session=session, role_id=role_id, menu_ids=valid_menu_ids)

    menus = crud.get_role_menus(session=session, role_id=role_id)
    return RoleMenusResponse(
        role_id=role_id,
        menus=[MenuResponse.model_validate(m) for m in menus],
    )


# ============================================================================
# 用户菜单路由
# ============================================================================

@router.get("/user/{user_id}", response_model=UserMenusResponse, summary="获取用户菜单")
def get_user_menus(
    user_id: int,
    session: SessionDep,
    current_user: CurrentUser,
) -> UserMenusResponse:
    """获取用户的菜单（根据用户角色计算）"""
    # 获取用户的角色
    roles, _ = rbac_crud.get_user_roles_and_permissions(session=session, user_id=user_id)
    role_ids = [r.id for r in roles if r.id]

    if not role_ids:
        return UserMenusResponse(menus=[])

    # 获取用户的可见菜单
    menus = crud.get_user_menus_by_roles(session=session, role_ids=role_ids)

    # 构建树形结构
    tree = build_tree(menus)

    return UserMenusResponse(menus=tree)
