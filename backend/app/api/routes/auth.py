from fastapi import APIRouter, Depends, Request
from sqlalchemy import select

from app.core.database import get_db, transactional
from app.core.deps import get_current_user
from app.core.exceptions import AppException
from app.core.response import success_response
from app.core.security import create_access_token, verify_password
from app.models import SysUser
from app.schemas.auth import LoginRequest, RegisterRequest, UserProfile
from app.services import user_service
from app.services.log_service import write_log

router = APIRouter(prefix="/auth", tags=["登录认证"])


@router.post("/login")
def login(payload: LoginRequest, request: Request, db=Depends(get_db)):
    user = db.scalar(
        select(SysUser).where(
            SysUser.username == payload.username,
            SysUser.is_delete == 0,
        )
    )
    if user is None or not verify_password(payload.password, user.password):
        raise AppException("用户名或密码错误")

    user_service.ensure_user_enabled(user)

    ip = request.client.host if request.client else ""
    with transactional(db):
        user_service.ensure_doctor_profile_for_user(db=db, user=user)
        write_log(
            db=db,
            user_id=user.id,
            operate_type="登录",
            content=f"登录系统: {user.username}",
            ip=ip,
        )

    data = {
        "token": create_access_token(subject=str(user.id), role=user.role),
        "user_info": UserProfile.model_validate(user).model_dump(),
    }
    return success_response(data=data, msg="登录成功")


@router.post("/register")
def register(payload: RegisterRequest, request: Request, db=Depends(get_db)):
    ip = request.client.host if request.client else ""
    with transactional(db):
        user = user_service.register_user(db=db, payload=payload, ip=ip)
    return success_response(
        data=UserProfile.model_validate(user).model_dump(),
        msg="注册成功",
    )


@router.post("/logout")
def logout():
    return success_response(msg="退出成功")


@router.get("/me")
def me(user: SysUser = Depends(get_current_user)):
    return success_response(data=UserProfile.model_validate(user).model_dump())
