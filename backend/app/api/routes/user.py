from fastapi import APIRouter, Depends, Query, Request

from app.core.database import get_db, transactional
from app.core.deps import CurrentUser, require_admin
from app.core.response import success_response
from app.schemas.user import (
    PasswordChange,
    UserCreate,
    UserOut,
    UserProfileDetailOut,
    UserProfileUpdate,
    UserUpdate,
)
from app.services import user_service

router = APIRouter(prefix="/user", tags=["用户管理"])


@router.get("/profile")
def get_current_profile(current_user: CurrentUser, db=Depends(get_db)):
    item = user_service.get_current_user_profile(db=db, current_user=current_user)
    return success_response(data=UserProfileDetailOut.model_validate(item).model_dump())


@router.put("/profile")
def update_current_profile(
    payload: UserProfileUpdate,
    request: Request,
    current_user: CurrentUser,
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    with transactional(db):
        item = user_service.update_current_user_profile(
            db=db,
            current_user=current_user,
            payload=payload,
            ip=ip,
        )
    return success_response(
        data=UserProfileDetailOut.model_validate(item).model_dump(),
        msg="修改成功",
    )


@router.post("/change-password")
def change_password(
    payload: PasswordChange,
    request: Request,
    current_user: CurrentUser,
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    with transactional(db):
        user_service.change_current_user_password(
            db=db,
            current_user=current_user,
            payload=payload,
            ip=ip,
        )
    return success_response(msg="密码修改成功")


@router.get("")
def list_users(
    user=Depends(require_admin),
    db=Depends(get_db),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=200),
    keyword: str | None = Query(default=None),
    role: str | None = Query(default=None),
):
    total, items = user_service.list_users(
        db=db,
        page=page,
        page_size=page_size,
        keyword=keyword,
        role=role,
    )
    data = {
        "total": total,
        "list": [UserOut.model_validate(item).model_dump() for item in items],
        "page": page,
        "page_size": page_size,
    }
    return success_response(data=data)


@router.post("")
def create_user(
    payload: UserCreate,
    request: Request,
    user=Depends(require_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    with transactional(db):
        item = user_service.create_user(
            db=db,
            payload=payload,
            operator_id=user.id,
            ip=ip,
        )
    return success_response(data=UserOut.model_validate(item).model_dump())


@router.put("/{user_id}")
def update_user(
    user_id: int,
    payload: UserUpdate,
    request: Request,
    user=Depends(require_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    with transactional(db):
        item = user_service.update_user(
            db=db,
            user_id=user_id,
            payload=payload,
            operator_id=user.id,
            ip=ip,
        )
    return success_response(data=UserOut.model_validate(item).model_dump())


@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    request: Request,
    user=Depends(require_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    with transactional(db):
        user_service.delete_user(
            db=db,
            user_id=user_id,
            operator_id=user.id,
            ip=ip,
        )
    return success_response(msg="删除成功")
