#!/usr/bin/env python3
"""
初始化数据库表和测试数据

根据 docs/04-data-model/data-governance-tables.md 定义创建所有 main-api 表
"""

import uuid
from datetime import datetime, timezone
from typing import Any

import sqlmodel.sql.sqltypes
from sqlalchemy import text
from sqlmodel import SQLModel, Session, create_engine, select

# 设置路径
import sys
sys.path.insert(0, "/Users/chris/claudecode/workspace/bdc_aiop/services/main-api")

from app.core.config import settings
from app.platform.auth.models import PlatformUser
from app.platform.rbac.models import Division, Role, Permission, UserDivision, RolePermission
from app.platform.menu.models import Menu, RoleMenu
from app.platform.system.models import (
    BusinessField, ArchiveType, DataSource, DataSourceSql,
    PromptTemplate, OcrModel, InterfaceConfig, SystemParam, AuditLog
)


def get_datetime_utc() -> datetime:
    return datetime.now(timezone.utc)


def init_tables():
    """创建所有缺失的表"""
    engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI))

    # 创建所有表
    SQLModel.metadata.create_all(
        engine,
        tables=[
            # platform/system models
            BusinessField.__table__,
            ArchiveType.__table__,
            DataSource.__table__,
            DataSourceSql.__table__,
            PromptTemplate.__table__,
            OcrModel.__table__,
            InterfaceConfig.__table__,
            SystemParam.__table__,
            AuditLog.__table__,
        ]
    )
    print("Tables created successfully")


def create_test_data():
    """创建测试数据"""
    engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI))

    with Session(engine) as session:
        # Disable autoflush to avoid premature flushes
        with session.no_autoflush:
            # ========== 1. 区县数据 (bdc_division) ==========
            divisions = [
                Division(division_code="BJ", division_name="北京市", parent_id=None, level=1, is_active=True, sort_order=1),
                Division(division_code="HD", division_name="海淀区", parent_id=1, level=2, is_active=True, sort_order=1),
                Division(division_code="CY", division_name="朝阳区", parent_id=1, level=2, is_active=True, sort_order=2),
                Division(division_code="XCH", division_name="西城区", parent_id=1, level=2, is_active=True, sort_order=3),
                Division(division_code="HD-JK", division_name="海淀区-经办窗口", parent_id=2, level=3, is_active=True, sort_order=1),
            ]
            for d in divisions:
                existing = session.exec(select(Division).where(Division.division_code == d.division_code)).first()
                if not existing:
                    session.merge(d)

            # ========== 2. 用户数据 (bdc_user) ==========
            users_data = [
                {
                    "username": "admin",
                    "real_name": "系统管理员",
                    "email": "admin@bdc.local",
                    "phone": "13800138000",
                    "is_active": True,
                    "is_superuser": True,
                    "hashed_password": "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.FRnFJ5p0p1Wlue",
                },
                {
                    "username": "operator",
                    "real_name": "操作员",
                    "email": "operator@bdc.local",
                    "phone": "13800138001",
                    "is_active": True,
                    "is_superuser": False,
                    "hashed_password": "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.FRnFJ5p0p1Wlue",
                },
            ]
            for user_data in users_data:
                existing = session.exec(select(PlatformUser).where(PlatformUser.username == user_data["username"])).first()
                if not existing:
                    session.add(PlatformUser(**user_data))

            # ========== 3. 角色数据 (bdc_role) ==========
            roles = [
                Role(role_code="SUPER_ADMIN", role_name="超级管理员", description="系统超级管理员", is_system=True),
                Role(role_code="CITY_ADMIN", role_name="市级管理员", description="市级管理员", is_system=True),
                Role(role_code="DIVISION_ADMIN", role_name="区县管理员", description="区县管理员", is_system=False),
                Role(role_code="OPERATOR", role_name="操作员", description="普通操作员", is_system=False),
            ]
            for r in roles:
                existing = session.exec(select(Role).where(Role.role_code == r.role_code)).first()
                if not existing:
                    session.merge(r)

            # ========== 4. 权限数据 (bdc_permission) ==========
            permissions = [
                Permission(perm_code="dg:division:read", perm_name="查看区县", resource_type="division", action="read"),
                Permission(perm_code="dg:division:create", perm_name="创建区县", resource_type="division", action="create"),
                Permission(perm_code="dg:division:update", perm_name="更新区县", resource_type="division", action="update"),
                Permission(perm_code="dg:division:delete", perm_name="删除区县", resource_type="division", action="delete"),
                Permission(perm_code="dg:ocr:submit", perm_name="提交OCR任务", resource_type="ocr", action="submit"),
                Permission(perm_code="dg:ocr:read", perm_name="查看OCR结果", resource_type="ocr", action="read"),
                Permission(perm_code="ocr:review:audit", perm_name="审阅工作台", resource_type="ocr", action="audit"),
                Permission(perm_code="dg:template:read", perm_name="查看模板", resource_type="template", action="read"),
                Permission(perm_code="dg:template:create", perm_name="创建模板", resource_type="template", action="create"),
                Permission(perm_code="dg:template:update", perm_name="更新模板", resource_type="template", action="update"),
                Permission(perm_code="dg:template:delete", perm_name="删除模板", resource_type="template", action="delete"),
                Permission(perm_code="dg:archive:read", perm_name="查看档案", resource_type="archive", action="read"),
                Permission(perm_code="dg:archive:create", perm_name="创建档案", resource_type="archive", action="create"),
                Permission(perm_code="dg:archive:update", perm_name="更新档案", resource_type="archive", action="update"),
                Permission(perm_code="dg:archive:delete", perm_name="删除档案", resource_type="archive", action="delete"),
                Permission(perm_code="dg:user:read", perm_name="查看用户", resource_type="user", action="read"),
                Permission(perm_code="dg:user:create", perm_name="创建用户", resource_type="user", action="create"),
                Permission(perm_code="dg:user:update", perm_name="更新用户", resource_type="user", action="update"),
                Permission(perm_code="dg:user:delete", perm_name="删除用户", resource_type="user", action="delete"),
                Permission(perm_code="dg:role:read", perm_name="查看角色", resource_type="role", action="read"),
                Permission(perm_code="dg:role:create", perm_name="创建角色", resource_type="role", action="create"),
                Permission(perm_code="dg:role:update", perm_name="更新角色", resource_type="role", action="update"),
                Permission(perm_code="dg:role:delete", perm_name="删除角色", resource_type="role", action="delete"),
                Permission(perm_code="dg:field:read", perm_name="查看字段", resource_type="field", action="read"),
                Permission(perm_code="dg:field:create", perm_name="创建字段", resource_type="field", action="create"),
                Permission(perm_code="dg:field:update", perm_name="更新字段", resource_type="field", action="update"),
                Permission(perm_code="dg:field:delete", perm_name="删除字段", resource_type="field", action="delete"),
            ]
            for p in permissions:
                existing = session.exec(select(Permission).where(Permission.perm_code == p.perm_code)).first()
                if not existing:
                    session.merge(p)

            session.flush()
            permission_id_map = {
                perm.perm_code: int(perm.id)
                for perm in session.exec(select(Permission)).all()
                if perm.perm_code is not None and perm.id is not None
            }

            # ========== 5. 角色-权限关联 ==========
            role_permissions = [
                # SUPER_ADMIN -> 所有权限
                *(RolePermission(role_id=1, permission_id=permission_id_map[p.perm_code]) for p in permissions if p.perm_code in permission_id_map),
                # CITY_ADMIN -> 市级管理权限
                RolePermission(role_id=2, permission_id=permission_id_map["dg:ocr:submit"]),
                RolePermission(role_id=2, permission_id=permission_id_map["dg:ocr:read"]),
                RolePermission(role_id=2, permission_id=permission_id_map["ocr:review:audit"]),
                RolePermission(role_id=2, permission_id=permission_id_map["dg:template:read"]),
                RolePermission(role_id=2, permission_id=permission_id_map["dg:template:create"]),
                RolePermission(role_id=2, permission_id=permission_id_map["dg:template:update"]),
                RolePermission(role_id=2, permission_id=permission_id_map["dg:archive:read"]),
                RolePermission(role_id=2, permission_id=permission_id_map["dg:archive:create"]),
                RolePermission(role_id=2, permission_id=permission_id_map["dg:archive:update"]),
                RolePermission(role_id=2, permission_id=permission_id_map["dg:user:read"]),
                RolePermission(role_id=2, permission_id=permission_id_map["dg:user:create"]),
                RolePermission(role_id=2, permission_id=permission_id_map["dg:user:update"]),
                RolePermission(role_id=2, permission_id=permission_id_map["dg:role:read"]),
                RolePermission(role_id=2, permission_id=permission_id_map["dg:role:create"]),
                RolePermission(role_id=2, permission_id=permission_id_map["dg:role:update"]),
                # OPERATOR -> 基础操作权限
                RolePermission(role_id=4, permission_id=permission_id_map["dg:ocr:submit"]),
                RolePermission(role_id=4, permission_id=permission_id_map["dg:ocr:read"]),
                RolePermission(role_id=4, permission_id=permission_id_map["ocr:review:audit"]),
                RolePermission(role_id=4, permission_id=permission_id_map["dg:template:read"]),
                RolePermission(role_id=4, permission_id=permission_id_map["dg:archive:read"]),
            ]
            for rp in role_permissions:
                existing = session.exec(select(RolePermission).where(
                    RolePermission.role_id == rp.role_id,
                    RolePermission.permission_id == rp.permission_id
                )).first()
                if not existing:
                    session.merge(rp)

            # ========== 6. 用户-区县关联 ==========
            # 通过用户名查询用户 ID，而不是使用硬编码的 UUID
            admin_user = session.exec(select(PlatformUser).where(PlatformUser.username == "admin")).first()
            operator_user = session.exec(select(PlatformUser).where(PlatformUser.username == "operator")).first()

            if admin_user and operator_user:
                user_divisions = [
                    UserDivision(user_id=admin_user.id, division_id=1, is_primary=True),
                    UserDivision(user_id=admin_user.id, division_id=2, is_primary=False),
                    UserDivision(user_id=operator_user.id, division_id=2, is_primary=True),
                ]
                for ud in user_divisions:
                    existing = session.exec(select(UserDivision).where(
                        UserDivision.user_id == ud.user_id,
                        UserDivision.division_id == ud.division_id
                    )).first()
                    if not existing:
                        session.merge(ud)

            # ========== 7. 业务字段数据 (bdc_business_field) ==========
            business_fields = [
                BusinessField(field_code="REGISTER_TIME", field_name="登记时间", field_type="date", field_category="时间类",
                             description="不动产登记受理时间", validation_rule=r"^\d{4}-\d{2}-\d{2}$", is_enum=False, is_public=True),
                BusinessField(field_code="ACCEPTANCE_TIME", field_name="受理时间", field_type="date", field_category="时间类",
                             description="登记受理时间", validation_rule=r"^\d{4}-\d{2}-\d{2}$", is_enum=False, is_public=True),
                BusinessField(field_code="APPROVAL_DATE", field_name="审批日期", field_type="date", field_category="时间类",
                             description="审批完成日期", validation_rule=r"^\d{4}-\d{2}-\d{2}$", is_enum=False, is_public=True),
                BusinessField(field_code="TRADE_PRICE", field_name="交易价格", field_type="number", field_category="金额类",
                             description="不动产交易价格", validation_rule=r"^\d+\.?\d*$", is_enum=False, is_public=True),
                BusinessField(field_code="REGISTER_FEE", field_name="登记费用", field_type="number", field_category="金额类",
                             description="登记手续费", validation_rule=r"^\d+\.?\d*$", is_enum=False, is_public=True),
                BusinessField(field_code="TAX_AMOUNT", field_name="税额", field_type="number", field_category="金额类",
                             description="缴纳税额", validation_rule=r"^\d+\.?\d*$", is_enum=False, is_public=True),
                BusinessField(field_code="PROPERTY_TYPE", field_name="房产类型", field_type="enum", field_category="类型类",
                             description="不动产类型", is_enum=True,
                             enum_values=["商品房", "经济适用房", "房改房", "拆迁安置房", "自建房", "其他"],
                             is_public=True),
                BusinessField(field_code="OWNER_TYPE", field_name="产权性质", field_type="enum", field_category="类型类",
                             description="产权性质", is_enum=True,
                             enum_values=["商品房", "房改房（成本价）", "房改房（优惠价）", "房改房（标准价）", "经适房", "其他"],
                             is_public=True),
                BusinessField(field_code="REGISTER_TYPE", field_name="登记类型", field_type="enum", field_category="类型类",
                             description="登记业务类型", is_enum=True,
                             enum_values=["首次登记", "转移登记", "变更登记", "注销登记", "抵押登记", "其他"],
                             is_public=True),
                BusinessField(field_code="PROPERTY_ADDRESS", field_name="不动产地址", field_type="text", field_category="地址类",
                             description="不动产详细地址", is_enum=False, is_public=True),
                BusinessField(field_code="OWNER_NAME", field_name="权利人姓名", field_type="text", field_category="人员类",
                             description="不动产权利人姓名", is_enum=False, is_public=True),
                BusinessField(field_code="OWNER_IDCARD", field_name="权利人身份证", field_type="text", field_category="人员类",
                             description="权利人身份证号", validation_rule=r"^\d{17}[\dXx]$", is_enum=False, is_public=True),
                BusinessField(field_code="CERTIFICATE_NO", field_name="不动产权证号", field_type="text", field_category="证号类",
                             description="不动产权证编号", is_enum=False, is_public=True),
                BusinessField(field_code="LAND_CERTIFICATE", field_name="土地证号", field_type="text", field_category="证号类",
                             description="土地使用权证编号", is_enum=False, is_public=True),
                BusinessField(field_code="BUILDING_AREA", field_name="建筑面积", field_type="number", field_category="面积类",
                             description="房屋建筑面积", validation_rule=r"^\d+\.?\d*$", example_value="120.50", is_enum=False, is_public=True),
                BusinessField(field_code="LAND_AREA", field_name="土地面积", field_type="number", field_category="面积类",
                             description="土地使用面积", validation_rule=r"^\d+\.?\d*$", example_value="80.25", is_enum=False, is_public=True),
            ]
            for bf in business_fields:
                existing = session.exec(select(BusinessField).where(BusinessField.field_code == bf.field_code)).first()
                if not existing:
                    session.merge(bf)

            # ========== 8. 档案类型数据 (bdc_archive_type) ==========
            archive_types = [
                ArchiveType(type_code="MAINTENANCE_CONTRACT", type_name="买卖合同", category="合同类",
                           match_keywords=["买卖", "合同", "房地产"], match_logic="any", priority=1, is_public=True),
                ArchiveType(type_code="MORTGAGE_CONTRACT", type_name="抵押合同", category="合同类",
                           match_keywords=["抵押", "借款", "担保"], match_logic="any", priority=2, is_public=True),
                ArchiveType(type_code="PROPERTY_CERTIFICATE", type_name="不动产权证", category="权证类",
                           match_keywords=["不动产权", "产权证", "房产证"], match_logic="any", priority=1, is_public=True),
                ArchiveType(type_code="LAND_CERTIFICATE", type_name="土地使用权证", category="权证类",
                           match_keywords=["土地", "使用权", "土地证"], match_logic="any", priority=2, is_public=True),
                ArchiveType(type_code="ID_CARD_COPY", type_name="身份证复印件", category="身份类",
                           match_keywords=["身份证", "身份"], match_logic="any", priority=3, is_public=True),
                ArchiveType(type_code="HOUSEHOLD_REGISTER", type_name="户口簿", category="身份类",
                           match_keywords=["户口", "户籍"], match_logic="any", priority=3, is_public=True),
            ]
            for at in archive_types:
                existing = session.exec(select(ArchiveType).where(ArchiveType.type_code == at.type_code)).first()
                if not existing:
                    session.merge(at)

            # ========== 9. OCR 模型配置 (bdc_ocr_model) ==========
            ocr_models = [
                OcrModel(division_id=0, model_name="Qwen2-VL-7B-Instruct", provider="ollama",
                        endpoint_url="http://localhost:11434/api/generate",
                        auth_type="none", timeout_seconds=120, is_active=True),
                OcrModel(division_id=0, model_name="InternVL2-8B", provider="ollama",
                        endpoint_url="http://localhost:11435/api/generate",
                        auth_type="none", timeout_seconds=120, is_active=True),
                OcrModel(division_id=0, model_name="OCR-Internal-Standard", provider="internal",
                        description="内部标准OCR模型", timeout_seconds=30, is_active=True),
            ]
            for om in ocr_models:
                existing = session.exec(select(OcrModel).where(OcrModel.model_name == om.model_name)).first()
                if not existing:
                    session.merge(om)

            # ========== 10. 系统参数 (bdc_system_param) ==========
            system_params = [
                SystemParam(param_key="ocr.default.model", param_value="Qwen2-VL-7B-Instruct",
                           param_type="STRING", description="默认OCR模型", is_public=True),
                SystemParam(param_key="ocr.timeout.seconds", param_value="120",
                           param_type="NUMBER", description="OCR超时秒数", is_public=True),
                SystemParam(param_key="ocr.max.retry", param_value="3",
                           param_type="NUMBER", description="OCR最大重试次数", is_public=True),
                SystemParam(param_key="validation.confidence.threshold", param_value="0.85",
                           param_type="NUMBER", description="置信度阈值", is_public=True),
                SystemParam(param_key="validation.auto.audit.enabled", param_value="false",
                           param_type="BOOLEAN", description="是否启用自动审核", is_public=True),
                SystemParam(param_key="archive.file.max.size", param_value="10485760",
                           param_type="NUMBER", description="档案文件最大大小(字节)", is_public=True),
                SystemParam(param_key="archive.file.allowed.types", param_value='["jpg","png","pdf"]',
                           param_type="JSON", description="允许的文件类型", is_public=True),
            ]
            for sp in system_params:
                existing = session.exec(select(SystemParam).where(SystemParam.param_key == sp.param_key)).first()
                if not existing:
                    session.merge(sp)

            # ========== 11. 接口配置 (bdc_interface_config) ==========
            interface_configs = [
                InterfaceConfig(interface_code="OCR_API", interface_name="OCR识别接口",
                              interface_type="ocr", endpoint_url="http://ocr-api:8001/api/v1/ocr/recognize",
                              request_method="POST", timeout_seconds=120, retry_count=3, is_active=True),
                InterfaceConfig(interface_code="ARCHIVE_STORAGE", interface_name="档案存储接口",
                              interface_type="storage", endpoint_url="http://minio:9000/bdc-archive",
                              request_method="POST", timeout_seconds=60, retry_count=2, is_active=True),
                InterfaceConfig(interface_code="ARCHIVE_QUERY", interface_name="档案查询接口",
                              interface_type="archive", endpoint_url="http://archive-api:8002/api/v1/archive/query",
                              request_method="GET", timeout_seconds=30, retry_count=2, is_active=True),
            ]
            for ic in interface_configs:
                existing = session.exec(select(InterfaceConfig).where(InterfaceConfig.interface_code == ic.interface_code)).first()
                if not existing:
                    session.merge(ic)

            # ========== 12. 提示词模板 (bdc_prompt_template) ==========
            prompt_templates = [
                PromptTemplate(template_name="通用OCR识别", template_type="system",
                             content="你是一个专业的不动产档案OCR识别助手。请仔细识别图片中的文字内容，并返回JSON格式的结果。",
                             is_public=True, is_active=True),
                PromptTemplate(template_name="合同识别", template_type="system",
                             content="你是一个专业的合同识别助手。请识别合同中的关键信息，包括当事人、标的物、金额、日期等。",
                             archive_type="MAINTENANCE_CONTRACT", is_public=True, is_active=True),
                PromptTemplate(template_name="权证识别", template_type="system",
                             content="你是一个专业的不动产权证识别助手。请识别权证上的证号、权利人、坐落、面积等信息。",
                             archive_type="PROPERTY_CERTIFICATE", is_public=True, is_active=True),
                PromptTemplate(template_name="用户确认提示", template_type="user",
                             content="请确认以上识别结果是否正确，如有错误请指出。",
                             is_public=True, is_active=True),
            ]
            for pt in prompt_templates:
                existing = session.exec(select(PromptTemplate).where(PromptTemplate.template_name == pt.template_name)).first()
                if not existing:
                    session.merge(pt)

            # ========== 13. 数据源配置 (bdc_data_source) ==========
            data_sources = [
                DataSource(name="海淀区Oracle源", division_id=2, is_public=False,
                          db_type="oracle", host="10.0.0.101", port=1521,
                          database_name="BDC_MAIN", username="bdc_reader",
                          password_enc="encrypted_password_placeholder",
                          is_active=True),
                DataSource(name="朝阳区Oracle源", division_id=3, is_public=False,
                          db_type="oracle", host="10.0.0.102", port=1521,
                          database_name="BDC_MAIN", username="bdc_reader",
                          password_enc="encrypted_password_placeholder",
                          is_active=True),
                DataSource(name="公共数据源", division_id=None, is_public=True,
                          db_type="postgresql", host="10.0.0.200", port=5432,
                          database_name="bdc_public", username="bdc_reader",
                          password_enc="encrypted_password_placeholder",
                          is_active=True),
            ]
            for ds in data_sources:
                existing = session.exec(select(DataSource).where(DataSource.name == ds.name)).first()
                if not existing:
                    session.merge(ds)

            # ========== 14. 数据源SQL模板 (bdc_data_source_sql) ==========
            data_source_sqls = [
                DataSourceSql(division_id=2, data_source_id=1, source_type="1100", archive_type="MAINTENANCE_CONTRACT",
                            sql_template="SELECT business_id, owner_name, property_address, trade_price, register_time FROM v_archive_1100 WHERE division_id = :division_id",
                            description="海淀区买卖合同查询", is_active=True),
                DataSourceSql(division_id=2, data_source_id=1, source_type="2020", archive_type="MORTGAGE_CONTRACT",
                            sql_template="SELECT business_id, owner_name, mortgage_amount, register_time FROM v_archive_2020 WHERE division_id = :division_id",
                            description="海淀区抵押合同查询", is_active=True),
                DataSourceSql(division_id=3, data_source_id=2, source_type="1100", archive_type="MAINTENANCE_CONTRACT",
                            sql_template="SELECT business_id, owner_name, property_address, trade_price FROM v_archive_1100_cq WHERE division_id = :division_id",
                            description="朝阳区买卖合同查询", is_active=True),
            ]
            for dss in data_source_sqls:
                existing = session.exec(select(DataSourceSql).where(
                    DataSourceSql.data_source_id == dss.data_source_id,
                    DataSourceSql.source_type == dss.source_type,
                    DataSourceSql.archive_type == dss.archive_type
                )).first()
                if not existing:
                    session.merge(dss)

            # ========== 15. 菜单数据 (bdc_menu) ==========
            menus = [
                # 父菜单
                Menu(id=1, name="首页", code="home", path="/", component="/index", icon="Home", order_num=0, menu_type="menu", is_visible=True),
                Menu(id=2, name="数据治理", code="dg", path="/data-governance", component="Layout", icon="Database", order_num=1, menu_type="directory", is_visible=True),
                Menu(id=3, name="系统管理", code="sys", path="/admin", component="Layout", icon="Settings", order_num=99, menu_type="directory", is_visible=True),
                # 数据治理子菜单
                Menu(id=10, name="模板验证", code="dg-template-validation", path="/data-governance/template-validation", component="/data-governance/template-validation/index", icon="FileCheck", order_num=1, menu_type="menu", parent_id=2, is_visible=True),
                Menu(id=11, name="模板管理", code="dg-template-list", path="/data-governance/template", component="/data-governance/template/index", icon="Files", order_num=2, menu_type="menu", parent_id=2, is_visible=True),
                Menu(id=12, name="OCR任务", code="dg-ocr-tasks", path="/data-governance/ocr/tasks", component="/data-governance/ocr/tasks/index", icon="ClipboardList", order_num=3, menu_type="menu", parent_id=2, is_visible=True),
                Menu(id=18, name="审阅工作台", code="ocr-review-workbench", path="/data-governance/ocr/review-workbench", component="/data-governance/ocr/review-workbench/index", icon="ClipboardCheck", order_num=4, menu_type="menu", parent_id=2, is_visible=True),
                Menu(id=13, name="档案管理", code="dg-archive", path="/data-governance/archive", component="/data-governance/archive/index", icon="FolderOpen", order_num=5, menu_type="menu", parent_id=2, is_visible=True),
                Menu(id=14, name="业务字段", code="dg-field", path="/data-governance/business-field", component="/data-governance/business-field/index", icon="List", order_num=6, menu_type="menu", parent_id=2, is_visible=True),
                Menu(id=15, name="冲突管理", code="dg-conflict", path="/data-governance/conflict", component="/data-governance/conflict/index", icon="AlertTriangle", order_num=7, menu_type="menu", parent_id=2, is_visible=True),
                Menu(id=16, name="统计分析", code="dg-statistics", path="/data-governance/statistics", component="/data-governance/statistics/index", icon="BarChart", order_num=8, menu_type="menu", parent_id=2, is_visible=True),
                Menu(id=17, name="用户组管理", code="sys-user-group", path="/admin/user-group", component="/admin/user-group/index", icon="Users", order_num=6, menu_type="menu", parent_id=3, is_visible=True),
                # 系统管理子菜单
                Menu(id=20, name="权限管理", code="sys-permission", path="/admin/permissions", component="/admin/permissions/index", icon="Lock", order_num=1, menu_type="menu", parent_id=3, is_visible=True),
                Menu(id=21, name="用户管理", code="sys-user", path="/admin/users", component="/admin/users/index", icon="Users", order_num=2, menu_type="menu", parent_id=3, is_visible=True),
                Menu(id=22, name="角色管理", code="sys-role", path="/admin/roles", component="/admin/roles/index", icon="Shield", order_num=3, menu_type="menu", parent_id=3, is_visible=True),
                Menu(id=23, name="菜单管理", code="sys-menu", path="/admin/menus", component="/admin/menus/index", icon="Menu", order_num=4, menu_type="menu", parent_id=3, is_visible=True),
                Menu(id=24, name="区县管理", code="sys-division", path="/admin/divisions", component="/admin/divisions/index", icon="MapPin", order_num=5, menu_type="menu", parent_id=3, is_visible=True),
            ]
            for m in menus:
                existing = session.exec(select(Menu).where(Menu.code == m.code)).first()
                if not existing:
                    session.merge(m)

            session.flush()
            menu_id_map = {
                menu.code: int(menu.id)
                for menu in session.exec(select(Menu)).all()
                if menu.code is not None and menu.id is not None
            }

            # ========== 16. 角色-菜单关联 ==========
            # 菜单 ID: 1=首页, 2=数据治理(父), 3=系统管理(父)
            #          10-18=数据治理子菜单, 20-24=系统管理子菜单
            all_menu_ids = [1, 2, 3, 10, 11, 12, 18, 13, 14, 15, 16, 17, 20, 21, 22, 23, 24]
            dg_menu_ids = [10, 11, 12, 18, 13, 14, 15, 16]
            sys_menu_ids = [20, 21, 22, 23, 24, 17]
            basic_menu_ids = [10, 11, 12, 18, 13]  # 基础菜单

            role_menus = [
                # SUPER_ADMIN (role_id=1) -> 所有菜单
                *[RoleMenu(role_id=1, menu_id=menu_id_map[m.code]) for m in menus if m.code in menu_id_map],
                # CITY_ADMIN (role_id=2) -> 数据治理 + 系统管理(权限/用户/角色)
                *[RoleMenu(role_id=2, menu_id=menu_id_map[m.code]) for m in menus if m.code in {"dg-template-validation", "dg-template-list", "dg-ocr-tasks", "ocr-review-workbench", "dg-archive", "dg-field", "dg-conflict", "dg-statistics"}],
                *[RoleMenu(role_id=2, menu_id=menu_id_map[m]) for m in ["sys-permission", "sys-user", "sys-role"] if m in menu_id_map],  # 权限/用户/角色管理
                # OPERATOR (role_id=4) -> 基础菜单
                *[RoleMenu(role_id=4, menu_id=menu_id_map[m.code]) for m in menus if m.code in {"dg-template-validation", "dg-template-list", "dg-ocr-tasks", "ocr-review-workbench", "dg-archive"}],
            ]
            for rm in role_menus:
                existing = session.exec(select(RoleMenu).where(
                    RoleMenu.role_id == rm.role_id,
                    RoleMenu.menu_id == rm.menu_id
                )).first()
                if not existing:
                    session.merge(rm)

        session.commit()
        print("Test data created successfully")


if __name__ == "__main__":
    print("Initializing database tables...")
    init_tables()
    print("\nCreating test data...")
    create_test_data()
    print("\nDone!")
