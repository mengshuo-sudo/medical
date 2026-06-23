from typing import Annotated

import jwt
from fastapi import Depends, Header
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.exceptions import AppException
from app.core.security import decode_access_token
from app.models import SysUser


DatabaseSession = Annotated[Session, Depends(get_db)]


def get_current_user(
    db: DatabaseSession,
    authorization: Annotated[str | None, Header()] = None,
) -> SysUser:
    if not authorization or not authorization.startswith("Bearer "):
        raise AppException("未登录或缺少 Token", code=401)

    token = authorization.split(" ", maxsplit=1)[1]
    try:
        payload = decode_access_token(token)
    except jwt.PyJWTError as exc:
        raise AppException("Token 无效或已过期", code=401) from exc

    user_id = int(payload["sub"])
    user = db.scalar(
        select(SysUser).where(SysUser.id == user_id, SysUser.is_delete == 0)
    )
    if user is None:
        raise AppException("用户不存在或已被删除", code=401)
    if user.status != "enabled":
        raise AppException("账号已停用，请联系管理员", code=401)
    return user


CurrentUser = Annotated[SysUser, Depends(get_current_user)]


def require_admin(user: CurrentUser) -> SysUser:
    if user.role != "admin":
        raise AppException("无权限", code=401)
    return user


def require_doctor_or_admin(user: CurrentUser) -> SysUser:
    if user.role not in {"admin", "doctor"}:
        raise AppException("无权限", code=401)
    return user
