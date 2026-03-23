"""
菜单模块 - CRUD 操作

提供菜单和角色菜单关联的数据库操作
"""

from typing import Optional

from sqlmodel import Session, select

from app.platform.menu.models import Menu, MenuCreate, MenuUpdate, RoleMenu


# ============================================================================
# Menu CRUD
# ============================================================================

def create_menu(*, session: Session, menu_in: MenuCreate) -> Menu:
    """创建菜单"""
    menu = Menu(**menu_in.model_dump())
    session.add(menu)
    session.commit()
    session.refresh(menu)
    return menu


def get_menu(*, session: Session, menu_id: int) -> Menu | None:
    """获取菜单"""
    return session.get(Menu, menu_id)


def get_menu_by_code(*, session: Session, code: str) -> Menu | None:
    """根据编码获取菜单"""
    statement = select(Menu).where(Menu.code == code)
    return session.exec(statement).first()


def get_menus(
    *,
    session: Session,
    skip: int = 0,
    limit: int = 100,
    menu_type: str | None = None,
    is_visible: bool | None = None,
) -> list[Menu]:
    """获取菜单列表"""
    statement = select(Menu)

    if menu_type:
        statement = statement.where(Menu.menu_type == menu_type)
    if is_visible is not None:
        statement = statement.where(Menu.is_visible == is_visible)

    statement = statement.order_by(Menu.order_num).offset(skip).limit(limit)
    return list(session.exec(statement).all())


def get_all_menus(*, session: Session) -> list[Menu]:
    """获取所有菜单"""
    statement = select(Menu).order_by(Menu.order_num)
    return list(session.exec(statement).all())


def get_visible_menus(*, session: Session) -> list[Menu]:
    """获取所有可见菜单"""
    statement = select(Menu).where(Menu.is_visible == True).order_by(Menu.order_num)
    return list(session.exec(statement).all())


def get_menu_tree(*, session: Session) -> list[Menu]:
    """获取菜单树"""
    return get_visible_menus(session=session)


def update_menu(*, session: Session, menu: Menu, menu_in: MenuUpdate) -> Menu:
    """更新菜单"""
    menu_data = menu_in.model_dump(exclude_unset=True)
    menu.sqlmodel_update(menu_data)
    session.add(menu)
    session.commit()
    session.refresh(menu)
    return menu


def delete_menu(*, session: Session, menu_id: int) -> bool:
    """删除菜单"""
    menu = session.get(Menu, menu_id)
    if menu:
        session.delete(menu)
        session.commit()
        return True
    return False


def get_children_menus(*, session: Session, parent_id: int) -> list[Menu]:
    """获取子菜单"""
    statement = select(Menu).where(Menu.parent_id == parent_id).order_by(Menu.order_num)
    return list(session.exec(statement).all())


def has_children(*, session: Session, menu_id: int) -> bool:
    """检查是否有子菜单"""
    statement = select(Menu).where(Menu.parent_id == menu_id)
    return session.exec(statement).first() is not None


# ============================================================================
# RoleMenu (角色菜单关联) CRUD
# ============================================================================

def assign_menus_to_role(
    *, session: Session, role_id: int, menu_ids: list[int]
) -> list[RoleMenu]:
    """为角色分配菜单（覆盖模式）"""
    # 删除现有关联
    statement = select(RoleMenu).where(RoleMenu.role_id == role_id)
    existing = session.exec(statement).all()
    for item in existing:
        session.delete(item)

    # 创建新关联
    role_menus = []
    for menu_id in menu_ids:
        rm = RoleMenu(role_id=role_id, menu_id=menu_id)
        session.add(rm)
        role_menus.append(rm)

    session.commit()
    for rm in role_menus:
        session.refresh(rm)
    return role_menus


def get_role_menus(*, session: Session, role_id: int) -> list[Menu]:
    """获取角色的所有菜单"""
    statement = select(Menu).join(
        RoleMenu, RoleMenu.menu_id == Menu.id
    ).where(RoleMenu.role_id == role_id).order_by(Menu.order_num)
    return list(session.exec(statement).all())


def get_user_menus_by_roles(
    *, session: Session, role_ids: list[int]
) -> list[Menu]:
    """根据角色列表获取用户可见的菜单"""
    if not role_ids:
        return []

    # 获取角色关联的所有菜单
    statement = select(Menu).join(
        RoleMenu, RoleMenu.menu_id == Menu.id
    ).where(
        RoleMenu.role_id.in_(role_ids),
        Menu.is_visible == True
    ).order_by(Menu.order_num)

    return list(session.exec(statement).all())


def get_all_visible_menus(*, session: Session) -> list[Menu]:
    """获取所有可见菜单（不考虑权限，用于管理员）"""
    statement = select(Menu).where(
        Menu.is_visible == True
    ).order_by(Menu.order_num)
    return list(session.exec(statement).all())


# ============================================================================
# 菜单树构建
# ============================================================================

def build_menu_tree(menus: list[Menu]) -> list[Menu]:
    """
    将扁平菜单列表构建为树形结构

    Args:
        menus: 菜单列表

    Returns:
        树形结构的菜单列表
    """
    menu_map = {m.id: m for m in menus if m.id}
    roots = []

    for menu in menus:
        if menu.parent_id is None or menu.parent_id not in menu_map:
            roots.append(menu)

    return roots


def get_user_menu_tree(*, session: Session, role_ids: list[int]) -> list[Menu]:
    """
    获取用户菜单树

    根据用户的角色获取可见菜单并构建为树形结构
    """
    menus = get_user_menus_by_roles(session=session, role_ids=role_ids)
    return menus  # 保持扁平，由前端构建树或后端构建
