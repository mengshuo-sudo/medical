from fastapi import APIRouter, Depends
from sqlalchemy import select

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.exceptions import AppException
from app.core.response import success_response
from app.core.security import create_access_token, verify_password
from app.models import SysUser
from app.schemas.auth import LoginRequest, UserProfile

router = APIRouter(prefix="/auth", tags=["登录认证"])


@router.post("/login")
def login(payload: LoginRequest, db=Depends(get_db)):
    user = db.scalar(
        select(SysUser).where(
            SysUser.username == payload.username,
            SysUser.is_delete == 0,
        )
    )
    if user is None or not verify_password(payload.password, user.password):
        raise AppException("用户名或密码错误")

    data = {
        "token": create_access_token(subject=str(user.id), role=user.role),
        "user_info": UserProfile.model_validate(user).model_dump(),
    }
    return success_response(data=data, msg="登录成功")


@router.post("/logout")
def logout():
    return success_response(msg="退出成功")


@router.get("/me")
def me(user: SysUser = Depends(get_current_user)):
    return success_response(data=UserProfile.model_validate(user).model_dump())
