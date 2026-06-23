from datetime import date

from fastapi import APIRouter, Depends, Query, Request

from app.core.database import get_db, transactional
from app.core.deps import CurrentUser, require_admin
from app.core.response import success_response
from app.schemas.doctor import (
    DoctorCreate,
    DoctorOut,
    DoctorUpdate,
    ScheduleCreate,
    ScheduleOut,
    ScheduleUpdate,
)
from app.services import doctor_service

router = APIRouter(prefix="/doctor", tags=["医生管理"])


@router.get("")
def list_doctors(
    user: CurrentUser,
    db=Depends(get_db),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=200),
    keyword: str | None = Query(default=None),
    real_name: str | None = Query(default=None),
    department: str | None = Query(default=None),
    title: str | None = Query(default=None),
):
    total, items = doctor_service.list_doctors(
        db=db,
        page=page,
        page_size=page_size,
        keyword=keyword,
        real_name=real_name,
        department=department,
        title=title,
    )
    data = {
        "total": total,
        "list": [DoctorOut.model_validate(item).model_dump() for item in items],
        "page": page,
        "page_size": page_size,
    }
    return success_response(data=data)


@router.get("/me")
def get_my_doctor_profile(user: CurrentUser, db=Depends(get_db)):
    doctor = doctor_service.get_my_doctor_profile(db=db, user=user, phone=user.phone)
    return success_response(data=DoctorOut.model_validate(doctor).model_dump())


@router.post("")
def create_doctor(
    payload: DoctorCreate,
    request: Request,
    user=Depends(require_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    with transactional(db):
        doctor = doctor_service.create_doctor(
            db=db,
            payload=payload,
            operator_id=user.id,
            ip=ip,
        )
    return success_response(data=DoctorOut.model_validate(doctor).model_dump())


@router.put("/{doctor_id}")
def update_doctor(
    doctor_id: int,
    payload: DoctorUpdate,
    request: Request,
    user=Depends(require_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    with transactional(db):
        doctor = doctor_service.update_doctor(
            db=db,
            doctor_id=doctor_id,
            payload=payload,
            operator_id=user.id,
            ip=ip,
        )
    return success_response(data=DoctorOut.model_validate(doctor).model_dump())


@router.post("/{doctor_id}/disable")
def disable_doctor_account(
    doctor_id: int,
    request: Request,
    user=Depends(require_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    with transactional(db):
        doctor = doctor_service.disable_doctor_account(
            db=db,
            doctor_id=doctor_id,
            operator_id=user.id,
            ip=ip,
        )
    return success_response(data=DoctorOut.model_validate(doctor).model_dump(), msg="停用成功")


@router.post("/{doctor_id}/enable")
def enable_doctor_account(
    doctor_id: int,
    request: Request,
    user=Depends(require_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    with transactional(db):
        doctor = doctor_service.enable_doctor_account(
            db=db,
            doctor_id=doctor_id,
            operator_id=user.id,
            ip=ip,
        )
    return success_response(data=DoctorOut.model_validate(doctor).model_dump(), msg="启用成功")


@router.post("/{doctor_id}/unbind")
def unbind_doctor_account(
    doctor_id: int,
    request: Request,
    user=Depends(require_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    with transactional(db):
        doctor = doctor_service.unbind_doctor_account(
            db=db,
            doctor_id=doctor_id,
            operator_id=user.id,
            ip=ip,
        )
    return success_response(data=DoctorOut.model_validate(doctor).model_dump(), msg="解绑成功")


@router.delete("/{doctor_id}")
def delete_doctor(
    doctor_id: int,
    request: Request,
    user=Depends(require_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    with transactional(db):
        doctor_service.delete_doctor(
            db=db,
            doctor_id=doctor_id,
            operator_id=user.id,
            ip=ip,
        )
    return success_response(msg="删除成功")


schedule_router = APIRouter(prefix="/schedule", tags=["医生排班"])


@schedule_router.get("")
def list_schedules(
    user: CurrentUser,
    db=Depends(get_db),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=200),
    doctor_id: int | None = Query(default=None, ge=1),
    duty_date: date | None = Query(default=None),
    department: str | None = Query(default=None),
):
    total, items = doctor_service.list_schedules(
        db=db,
        page=page,
        page_size=page_size,
        doctor_id=doctor_id,
        duty_date=duty_date,
        department=department,
    )
    data = {
        "total": total,
        "list": [ScheduleOut.model_validate(item).model_dump() for item in items],
        "page": page,
        "page_size": page_size,
    }
    return success_response(data=data)


@schedule_router.get("/my")
def list_my_schedules(
    user: CurrentUser,
    db=Depends(get_db),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=200),
    duty_date: date | None = Query(default=None),
):
    total, items = doctor_service.list_my_schedules(
        db=db,
        phone=user.phone,
        page=page,
        page_size=page_size,
        duty_date=duty_date,
        user=user,
    )
    data = {
        "total": total,
        "list": [ScheduleOut.model_validate(item).model_dump() for item in items],
        "page": page,
        "page_size": page_size,
    }
    return success_response(data=data)


@schedule_router.post("")
def create_schedule(
    payload: ScheduleCreate,
    request: Request,
    user=Depends(require_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    with transactional(db):
        schedule = doctor_service.create_schedule(
            db=db,
            payload=payload,
            operator_id=user.id,
            ip=ip,
        )
    return success_response(data=ScheduleOut.model_validate(schedule).model_dump())


@schedule_router.put("/{schedule_id}")
def update_schedule(
    schedule_id: int,
    payload: ScheduleUpdate,
    request: Request,
    user=Depends(require_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    with transactional(db):
        schedule = doctor_service.update_schedule(
            db=db,
            schedule_id=schedule_id,
            payload=payload,
            operator_id=user.id,
            ip=ip,
        )
    return success_response(data=ScheduleOut.model_validate(schedule).model_dump())


@schedule_router.delete("/{schedule_id}")
def delete_schedule(
    schedule_id: int,
    request: Request,
    user=Depends(require_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    with transactional(db):
        doctor_service.delete_schedule(
            db=db,
            schedule_id=schedule_id,
            operator_id=user.id,
            ip=ip,
        )
    return success_response(msg="取消成功")
