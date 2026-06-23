from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.models import Bill, MedicalRecord, Patient
from app.services.log_service import write_log
from app.services.pagination import paginate


def _bill_list_stmt(
    db: Session,
    patient_id: int | None = None,
    patient_name: str | None = None,
    status: str | None = None,
    pay_date=None,
):
    stmt = select(Bill).where(Bill.is_delete == 0)
    if patient_id:
        stmt = stmt.where(Bill.patient_id == patient_id)
    if patient_name:
        stmt = stmt.join(Patient, Patient.id == Bill.patient_id).where(
            Patient.is_delete == 0,
            Patient.name.like(f"%{patient_name}%"),
        )
    if status:
        stmt = stmt.where(Bill.status == status)
    if pay_date is not None:
        stmt = stmt.where(func.date(Bill.pay_time) == pay_date)
    return stmt.order_by(Bill.id.desc())


def list_bills(
    db: Session,
    page: int,
    page_size: int,
    patient_id: int | None = None,
    patient_name: str | None = None,
    status: str | None = None,
    pay_date=None,
):
    stmt = _bill_list_stmt(
        db=db,
        patient_id=patient_id,
        patient_name=patient_name,
        status=status,
        pay_date=pay_date,
    )
    return paginate(db, stmt, page, page_size)


def export_bills(
    db: Session,
    patient_id: int | None = None,
    patient_name: str | None = None,
    status: str | None = None,
    pay_date=None,
) -> list[Bill]:
    stmt = _bill_list_stmt(
        db=db,
        patient_id=patient_id,
        patient_name=patient_name,
        status=status,
        pay_date=pay_date,
    )
    return db.scalars(stmt).all()


def get_bill(db: Session, bill_id: int) -> Bill:
    bill = db.scalar(select(Bill).where(Bill.id == bill_id, Bill.is_delete == 0))
    if bill is None:
        raise AppException("账单不存在")
    return bill


def create_bill(db: Session, payload, operator_id: int, ip: str) -> Bill:
    patient = db.scalar(
        select(Patient).where(Patient.id == payload.patient_id, Patient.is_delete == 0)
    )
    if patient is None:
        raise AppException("患者不存在")

    medical = db.scalar(
        select(MedicalRecord).where(
            MedicalRecord.id == payload.medical_id,
            MedicalRecord.is_delete == 0,
        )
    )
    if medical is None:
        raise AppException("病历不存在")

    total = payload.register_fee + payload.check_fee + payload.medicine_fee + payload.treat_fee
    bill = Bill(
        patient_id=payload.patient_id,
        medical_id=payload.medical_id,
        register_fee=payload.register_fee,
        check_fee=payload.check_fee,
        medicine_fee=payload.medicine_fee,
        treat_fee=payload.treat_fee,
        total_money=total,
        status="未结算",
    )
    db.add(bill)
    db.flush()
    db.refresh(bill)
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="新增",
        content=f"新增账单: {bill.id}",
        ip=ip,
    )
    return bill


def update_bill(db: Session, bill_id: int, payload, operator_id: int, ip: str) -> Bill:
    bill = get_bill(db, bill_id)
    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(bill, key, value)

    bill.total_money = bill.register_fee + bill.check_fee + bill.medicine_fee + bill.treat_fee
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="修改",
        content=f"修改账单: {bill_id}",
        ip=ip,
    )
    return bill


def pay_bill(
    db: Session,
    bill_id: int,
    operator_id: int,
    ip: str,
    pay_time: datetime | None = None,
) -> Bill:
    bill = get_bill(db, bill_id)
    if bill.status == "已结算":
        raise AppException("账单已结算，无需重复操作")
    bill.status = "已结算"
    bill.pay_time = pay_time or datetime.now()
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="修改",
        content=f"账单结算: {bill_id}",
        ip=ip,
    )
    return bill


def delete_bill(db: Session, bill_id: int, operator_id: int, ip: str) -> None:
    bill = get_bill(db, bill_id)
    bill.is_delete = 1
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="删除",
        content=f"删除账单: {bill_id}",
        ip=ip,
    )
