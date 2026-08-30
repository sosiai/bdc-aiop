"""
认证模块 - API 路由

提供 JWT 登录、登出、刷新令牌等接口
路由前缀: /api/v1/auth
"""

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, HTTPException, Request, status
from sqlmodel import Session, select

from app.api.deps import CurrentUser, SessionDep
from app.core import security
from app.core.config import settings
from app.core.security import create_access_token, get_password_hash, verify_password
from app.platform.auth.models import PlatformUser
from app.platform.auth.schemas import (
    ChangePasswordRequest,
    LoginRequest,
    LogoutResponse,
    RefreshTokenRequest,
    Token,
    TokenPayload,
    UserProfileResponse,
)

router = APIRouter(prefix="/auth", tags=["认证模块"])


# ============================================================================
# 辅助函数
# ============================================================================

# 用于防止时序攻击的虚拟密码哈希
DUMMY_HASH = "$argon2id$v=19$m=65536,t=3,p=4$MjQyZWE1MzBjYjJlZTI0Yw$YTU4NGM5ZTZmYjE2NzZlZjY0ZWY3ZGRkY2U2OWFjNjk"


def authenticate(session: Session, username: str, password: str) -> PlatformUser | None:
    """
    验证用户凭证（通过用户名）

    使用时序安全的方式验证密码，防止时序攻击
    """
    statement = select(PlatformUser).where(PlatformUser.username == username)
    user = session.exec(statement).first()

    if not user:
        verify_password(password, DUMMY_HASH)
        return None

    verified, _ = verify_password(password, user.hashed_password)
    if not verified:
        return None

    if not user.is_active:
        return None

    return user


def authenticate_by_email(session: Session, email: str, password: str) -> PlatformUser | None:
    """
    验证用户凭证（通过邮箱）

    使用时序安全的方式验证密码，防止时序攻击
    """
    statement = select(PlatformUser).where(PlatformUser.email == email)
    user = session.exec(statement).first()

    if not user:
        verify_password(password, DUMMY_HASH)
        return None

    verified, _ = verify_password(password, user.hashed_password)
    if not verified:
        return None

    if not user.is_active:
        return None

    return user


def create_tokens(user_id: int) -> tuple[str, str, int]:
    """
    创建访问令牌和刷新令牌

    Returns:
        (access_token, refresh_token, expires_in)
    """
    expires_delta = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    expires_in = int(expires_delta.total_seconds())

    access_token = create_access_token(
        subject=str(user_id),
        expires_delta=expires_delta,
        additional_claims={"type": "access"},
    )

    refresh_expires_delta = timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    refresh_token = create_access_token(
        subject=f"{user_id}:refresh",
        expires_delta=refresh_expires_delta,
        additional_claims={"type": "refresh"},
    )

    return access_token, refresh_token, expires_in


def update_last_login(session: Session, user: PlatformUser, ip_address: str | None = None) -> None:
    """更新用户最后登录信息"""
    user.last_login_at = datetime.now(timezone.utc)
    if ip_address:
        user.last_login_ip = ip_address
    session.add(user)
    session.commit()


# ============================================================================
# API 路由
# ============================================================================

@router.post("/login", response_model=Token, summary="用户登录")
def login(
    request: Request,
    body: LoginRequest,
    session: SessionDep,
) -> Token:
    """
    用户登录接口

    - 使用用户名密码登录
    - 返回 access_token 和 refresh_token
    - 支持 Token 刷新
    """
    # 获取客户端 IP
    client_ip = request.client.host if request.client else None

    user = authenticate(session, body.username, body.password)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token, refresh_token, expires_in = create_tokens(user.id)
    update_last_login(session, user, client_ip)

    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=expires_in,
    )


@router.post("/logout", response_model=LogoutResponse, summary="用户登出")
def logout(current_user: CurrentUser) -> LogoutResponse:
    """
    用户登出接口

    注意: 由于 JWT 是无状态的，令牌在过期前仍然有效
    前端应删除本地存储的令牌
    """
    # TODO: 可选：将 token 加入黑名单（需要 Redis 支持）
    return LogoutResponse(message="登出成功")


@router.post("/refresh", response_model=Token, summary="刷新令牌")
def refresh_token(
    body: RefreshTokenRequest,
    session: SessionDep,
) -> Token:
    """
    刷新访问令牌

    - 使用 refresh_token 获取新的 access_token
    - refresh_token 有效期更长
    """
    try:
        payload = security.jwt.decode(
            body.refresh_token,
            settings.SECRET_KEY,
            algorithms=[security.ALGORITHM]
        )
        token_data = TokenPayload(**payload)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的刷新令牌",
        )

    if token_data.type != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="令牌类型不正确",
        )

    try:
        user_id = int(token_data.sub.split(":")[0])
    except (ValueError, AttributeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的令牌载荷",
        )

    user = session.get(PlatformUser, user_id)
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在或已被禁用",
        )

    access_token, new_refresh_token, expires_in = create_tokens(user.id)

    return Token(
        access_token=access_token,
        refresh_token=new_refresh_token,
        token_type="bearer",
        expires_in=expires_in,
    )


@router.post("/change-password", response_model=LogoutResponse, summary="修改密码")
def change_password(
    body: ChangePasswordRequest,
    session: SessionDep,
    current_user: CurrentUser,
) -> LogoutResponse:
    """
    修改当前用户密码
    """
    verified, _ = verify_password(body.old_password, current_user.hashed_password)
    if not verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="旧密码不正确",
        )

    current_user.hashed_password = get_password_hash(body.new_password)
    session.add(current_user)
    session.commit()

    return LogoutResponse(message="密码修改成功")


@router.get("/me", response_model=UserProfileResponse, summary="获取当前用户信息")
def get_current_user_info(current_user: CurrentUser) -> UserProfileResponse:
    """
    获取当前登录用户的信息
    """
    return UserProfileResponse(
        id=str(current_user.id),
        username=current_user.username,
        real_name=current_user.real_name,
        email=current_user.email,
        phone=current_user.phone,
        avatar_url=current_user.avatar_url,
        is_active=current_user.is_active,
        is_superuser=getattr(current_user, "is_superuser", False),
        last_login_at=current_user.last_login_at,
        last_login_ip=current_user.last_login_ip,
        created_at=current_user.created_at,
    )
