from datetime import date
from io import BytesIO

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import StreamingResponse
from openpyxl import Workbook

from app.core.database import get_db, transactional
from app.core.deps import CurrentUser, require_doctor_or_admin
from app.core.response import success_response
from app.schemas.check import CheckCreate, CheckOut, CheckReport, CheckUpdate
from app.services import check_service
from app.services.permission_service import get_doctor_id_by_user

router = APIRouter(prefix="/check", tags=["检查检验"])


@router.get("")
def list_checks(
    user: CurrentUser,
    db=Depends(get_db),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=200),
    medical_id: int | None = Query(default=None, ge=1),
    patient_name: str | None = Query(default=None),
    check_time: date | None = Query(default=None),
):
    doctor_scope_id = get_doctor_id_by_user(db, user)
    total, items = check_service.list_checks(
        db=db,
        page=page,
        page_size=page_size,
        medical_id=medical_id,
        patient_name=patient_name,
        check_date=check_time,
        doctor_id=doctor_scope_id,
    )
    data = {
        "total": total,
        "list": [CheckOut.model_validate(item).model_dump() for item in items],
        "page": page,
        "page_size": page_size,
    }
    return success_response(data=data)


@router.post("")
def create_check(
    payload: CheckCreate,
    request: Request,
    user=Depends(require_doctor_or_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    doctor_scope_id = get_doctor_id_by_user(db, user)
    with transactional(db):
        record = check_service.create_check_for_doctor(
            db=db,
            payload=payload,
            operator_id=user.id,
            ip=ip,
            doctor_id=doctor_scope_id,
        )
    return success_response(data=CheckOut.model_validate(record).model_dump())


@router.put("/{check_id}")
def update_check(
    check_id: int,
    payload: CheckUpdate,
    request: Request,
    user=Depends(require_doctor_or_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    doctor_scope_id = get_doctor_id_by_user(db, user)
    with transactional(db):
        record = check_service.update_check_for_doctor(
            db=db,
            check_id=check_id,
            payload=payload,
            operator_id=user.id,
            ip=ip,
            doctor_id=doctor_scope_id,
        )
    return success_response(data=CheckOut.model_validate(record).model_dump())


@router.get("/report/{check_id}")
def get_report(check_id: int, user: CurrentUser, db=Depends(get_db)):
    doctor_scope_id = get_doctor_id_by_user(db, user)
    record = check_service.get_report_for_doctor(
        db=db,
        check_id=check_id,
        doctor_id=doctor_scope_id,
    )
    data = CheckReport(check=CheckOut.model_validate(record))
    return success_response(data=data.model_dump())


@router.get("/export/{medical_id}")
def export_checks(
    medical_id: int,
    user=Depends(require_doctor_or_admin),
    db=Depends(get_db),
):
    doctor_scope_id = get_doctor_id_by_user(db, user)
    _, items = check_service.list_checks(
        db=db,
        page=1,
        page_size=500,
        medical_id=medical_id,
        patient_name=None,
        check_date=None,
        doctor_id=doctor_scope_id,
    )
    wb = Workbook()
    ws = wb.active
    ws.title = "checks"
    ws.append(
        ["ID", "病历ID", "患者", "接诊医生", "检查项目", "结果", "检查医生", "检查时间", "创建时间", "更新时间"]
    )
    for item in items:
        ws.append(
            [
                item.id,
                item.medical_id,
                item.patient_name,
                item.doctor_name,
                item.check_item,
                item.result,
                item.check_doctor,
                str(item.check_time),
                str(item.create_time),
                str(item.update_time),
            ]
        )
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    headers = {
        "Content-Disposition": f"attachment; filename*=UTF-8''checks_{medical_id}.xlsx"
    }
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers=headers,
    )
