from datetime import date
from io import BytesIO

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import StreamingResponse
from openpyxl import Workbook

from app.core.database import get_db, transactional
from app.core.deps import CurrentUser, require_admin, require_doctor_or_admin
from app.core.response import success_response
from app.schemas.bill import BillCreate, BillOut, BillPayRequest, BillUpdate
from app.services import bill_service
from app.services import stat_service
from app.services.permission_service import get_doctor_id_by_user

router = APIRouter(prefix="/bill", tags=["费用账单"])


@router.get("")
def list_bills(
    user: CurrentUser,
    db=Depends(get_db),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=200),
    patient_id: int | None = Query(default=None, ge=1),
    patient_name: str | None = Query(default=None),
    status: str | None = Query(default=None),
    pay_time: date | None = Query(default=None),
):
    doctor_scope_id = get_doctor_id_by_user(db, user)
    total, items = bill_service.list_bills(
        db=db,
        page=page,
        page_size=page_size,
        patient_id=patient_id,
        patient_name=patient_name,
        status=status,
        pay_date=pay_time,
        doctor_id=doctor_scope_id,
    )
    data = {
        "total": total,
        "list": [BillOut.model_validate(item).model_dump() for item in items],
        "page": page,
        "page_size": page_size,
    }
    return success_response(data=data)


@router.get("/{bill_id}")
def get_bill(bill_id: int, user: CurrentUser, db=Depends(get_db)):
    doctor_scope_id = get_doctor_id_by_user(db, user)
    bill = bill_service.get_bill_for_doctor(db=db, bill_id=bill_id, doctor_id=doctor_scope_id)
    return success_response(data=BillOut.model_validate(bill).model_dump())


@router.post("")
def create_bill(
    payload: BillCreate,
    request: Request,
    user=Depends(require_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    with transactional(db):
        bill = bill_service.create_bill(
            db=db,
            payload=payload,
            operator_id=user.id,
            ip=ip,
        )
    return success_response(data=BillOut.model_validate(bill).model_dump())


@router.put("/{bill_id}")
def update_bill(
    bill_id: int,
    payload: BillUpdate,
    request: Request,
    user=Depends(require_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    with transactional(db):
        bill = bill_service.update_bill(
            db=db,
            bill_id=bill_id,
            payload=payload,
            operator_id=user.id,
            ip=ip,
        )
    return success_response(data=BillOut.model_validate(bill).model_dump())


@router.put("/{bill_id}/pay")
def pay_bill(
    bill_id: int,
    payload: BillPayRequest,
    request: Request,
    user=Depends(require_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    with transactional(db):
        bill = bill_service.pay_bill(
            db=db,
            bill_id=bill_id,
            operator_id=user.id,
            ip=ip,
            pay_time=payload.pay_time,
        )
    return success_response(data=BillOut.model_validate(bill).model_dump(), msg="结算成功")


@router.delete("/{bill_id}")
def delete_bill(
    bill_id: int,
    request: Request,
    user=Depends(require_admin),
    db=Depends(get_db),
):
    ip = request.client.host if request.client else ""
    with transactional(db):
        bill_service.delete_bill(
            db=db,
            bill_id=bill_id,
            operator_id=user.id,
            ip=ip,
        )
    return success_response(msg="删除成功")


@router.get("/stat")
def bill_stat(
    user=Depends(require_doctor_or_admin),
    db=Depends(get_db),
    type: str = Query(default="month"),
):
    if user.role != "admin":
        return success_response(data={"x": [], "y": []})
    x, y = stat_service.bill_revenue_stat(db=db, type_=type)
    return success_response(data={"x": x, "y": y})


@router.get("/export")
def export_bills(
    user=Depends(require_doctor_or_admin),
    db=Depends(get_db),
    patient_id: int | None = Query(default=None, ge=1),
    patient_name: str | None = Query(default=None),
    status: str | None = Query(default=None),
    pay_time: date | None = Query(default=None),
):
    doctor_scope_id = get_doctor_id_by_user(db, user)
    items = bill_service.export_bills(
        db=db,
        patient_id=patient_id,
        patient_name=patient_name,
        status=status,
        pay_date=pay_time,
        doctor_id=doctor_scope_id,
    )
    wb = Workbook()
    ws = wb.active
    ws.title = "bills"
    ws.append(
        [
            "ID",
            "患者",
            "病历ID",
            "接诊医生",
            "就诊日期",
            "挂号费",
            "检查费",
            "药费",
            "治疗费",
            "总金额",
            "状态",
            "支付时间",
            "创建时间",
            "更新时间",
        ]
    )
    for item in items:
        ws.append(
            [
                item.id,
                item.patient_name,
                item.medical_id,
                item.doctor_name,
                str(item.visit_date) if item.visit_date else "",
                item.register_fee,
                item.check_fee,
                item.medicine_fee,
                item.treat_fee,
                item.total_money,
                item.status,
                str(item.pay_time) if item.pay_time else "",
                str(item.create_time),
                str(item.update_time),
            ]
        )
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    headers = {"Content-Disposition": "attachment; filename*=UTF-8''bills.xlsx"}
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers=headers,
    )
