from datetime import date

from fastapi import APIRouter, Depends, Query, Request

from app.core.database import get_db, transactional
from app.core.deps import CurrentUser, require_admin, require_doctor_or_admin
from app.core.response import success_response
from app.schemas.medical import MedicalCreate, MedicalOut, MedicalPrintData, MedicalUpdate
from app.services import medical_service
from app.services.permission_service import get_doctor_id_by_user

router = APIRouter(prefix="/medical", tags=["病历管理"])


@router.get("")
def list_medicals(
    user: CurrentUser,
    db=Depends(get_db),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=200),
    keyword: str | None = Query(default=None),
    patient_id: int | None = Query(default=None, ge=1),
    patient_name: str | None = Query(default=None),
    doctor_id: int | None = Query(default=None, ge=1),
    visit_date: date | None = Query(default=None),
):
    doctor_scope_id = get_doctor_id_by_user(db, user)
    total, items = medical_service.list_medicals(
        db=db,
        page=page,
        page_size=page_size,
        keyword=keyword,
        patient_id=patient_id,
        patient_name=patient_name,
        doctor_id=doctor_scope_id or doctor_id,
        visit_date=visit_date,
    )
    data = {
        "total": total,
        "list": [MedicalOut.model_validate(item).model_dump() for item in items],
        "page": page,
        "page_size": page_size,
    }
    return success_response(data=data)


@router.get("/{medical_id}")
def get_medical(medical_id: int, user: CurrentUser, db=Depends(get_db)):
    doctor_scope_id = get_doctor_id_by_user(db, user)
    medical = medical_service.get_medical_for_doctor(
        db=db,
        medical_id=medical_id,
        doctor_id=doctor_scope_id,
    )
    return success_response(data=MedicalOut.model_validate(medical).model_dump())


@router.post("")
def create_medical(
    payload: MedicalCreate,
    request: Request,
    user=Depends(require_doctor_or_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    doctor_scope_id = get_doctor_id_by_user(db, user)
    with transactional(db):
        medical = medical_service.create_medical_for_doctor(
            db=db,
            payload=payload,
            operator_id=user.id,
            ip=ip,
            doctor_id=doctor_scope_id,
        )
    return success_response(data=MedicalOut.model_validate(medical).model_dump())


@router.put("/{medical_id}")
def update_medical(
    medical_id: int,
    payload: MedicalUpdate,
    request: Request,
    user=Depends(require_doctor_or_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    doctor_scope_id = get_doctor_id_by_user(db, user)
    with transactional(db):
        medical = medical_service.update_medical_for_doctor(
            db=db,
            medical_id=medical_id,
            payload=payload,
            operator_id=user.id,
            ip=ip,
            doctor_id=doctor_scope_id,
        )
    return success_response(data=MedicalOut.model_validate(medical).model_dump())


@router.delete("/{medical_id}")
def delete_medical(
    medical_id: int,
    request: Request,
    user=Depends(require_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    with transactional(db):
        medical_service.delete_medical(
            db=db,
            medical_id=medical_id,
            operator_id=user.id,
            ip=ip,
        )
    return success_response(msg="删除成功")


@router.get("/print/{medical_id}")
def print_medical(medical_id: int, user: CurrentUser, db=Depends(get_db)):
    doctor_scope_id = get_doctor_id_by_user(db, user)
    medical = medical_service.get_medical_for_doctor(
        db=db,
        medical_id=medical_id,
        doctor_id=doctor_scope_id,
    )
    data = MedicalPrintData(medical=MedicalOut.model_validate(medical))
    return success_response(data=data.model_dump())
