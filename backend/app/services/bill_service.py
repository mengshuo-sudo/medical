from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import AppException
from app.models import Bill, MedicalRecord, Patient
from app.services.log_service import write_log
from app.services.pagination import paginate


BILL_NOT_FOUND_MESSAGE = "账单不存在"
PATIENT_NOT_FOUND_MESSAGE = "患者不存在"
MEDICAL_NOT_FOUND_MESSAGE = "病历不存在"
UNPAID_STATUS = "未结算"
PAID_STATUS = "已结算"


def _decorate_bills(items: list[Bill]) -> None:
    for item in items:
        patient = item.patient
        medical = item.medical_record
        doctor = medical.doctor if medical else None

        setattr(item, "patient_name", patient.name if patient else "")
        setattr(item, "doctor_name", doctor.real_name if doctor else "")
        setattr(item, "visit_date", medical.visit_date if medical else None)


def _bill_list_stmt(
    patient_id: int | None = None,
    patient_name: str | None = None,
    status: str | None = None,
    pay_date=None,
    doctor_id: int | None = None,
):
    stmt = (
        select(Bill)
        .options(
            selectinload(Bill.patient),
            selectinload(Bill.medical_record).selectinload(MedicalRecord.doctor),
        )
        .where(Bill.is_delete == 0)
    )
    if patient_id:
        stmt = stmt.where(Bill.patient_id == patient_id)
    if doctor_id is not None:
        stmt = stmt.join(MedicalRecord, MedicalRecord.id == Bill.medical_id).where(
            MedicalRecord.is_delete == 0,
            MedicalRecord.doctor_id == doctor_id,
        )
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
    doctor_id: int | None = None,
):
    stmt = _bill_list_stmt(
        patient_id=patient_id,
        patient_name=patient_name,
        status=status,
        pay_date=pay_date,
        doctor_id=doctor_id,
    )
    total, items = paginate(db, stmt, page, page_size)
    _decorate_bills(items)
    return total, items


def export_bills(
    db: Session,
    patient_id: int | None = None,
    patient_name: str | None = None,
    status: str | None = None,
    pay_date=None,
    doctor_id: int | None = None,
) -> list[Bill]:
    stmt = _bill_list_stmt(
        patient_id=patient_id,
        patient_name=patient_name,
        status=status,
        pay_date=pay_date,
        doctor_id=doctor_id,
    )
    items = db.scalars(stmt).all()
    _decorate_bills(items)
    return items


def get_bill(db: Session, bill_id: int) -> Bill:
    bill = db.scalar(
        select(Bill)
        .options(
            selectinload(Bill.patient),
            selectinload(Bill.medical_record).selectinload(MedicalRecord.doctor),
        )
        .where(Bill.id == bill_id, Bill.is_delete == 0)
    )
    if bill is None:
        raise AppException(BILL_NOT_FOUND_MESSAGE)
    _decorate_bills([bill])
    return bill


def get_bill_for_doctor(db: Session, bill_id: int, doctor_id: int | None = None) -> Bill:
    bill = get_bill(db, bill_id)
    medical = bill.medical_record
    if doctor_id is not None and (medical is None or medical.doctor_id != doctor_id):
        raise AppException("医生仅可查看本人账单")
    return bill


def create_bill(db: Session, payload, operator_id: int, ip: str) -> Bill:
    patient = db.scalar(
        select(Patient).where(Patient.id == payload.patient_id, Patient.is_delete == 0)
    )
    if patient is None:
        raise AppException(PATIENT_NOT_FOUND_MESSAGE)

    medical = db.scalar(
        select(MedicalRecord).where(
            MedicalRecord.id == payload.medical_id,
            MedicalRecord.is_delete == 0,
        )
    )
    if medical is None:
        raise AppException(MEDICAL_NOT_FOUND_MESSAGE)

    total_money = payload.register_fee + payload.check_fee + payload.medicine_fee + payload.treat_fee
    bill = Bill(
        patient_id=payload.patient_id,
        medical_id=payload.medical_id,
        register_fee=payload.register_fee,
        check_fee=payload.check_fee,
        medicine_fee=payload.medicine_fee,
        treat_fee=payload.treat_fee,
        total_money=total_money,
        status=UNPAID_STATUS,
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
    return get_bill(db, bill.id)


def update_bill(db: Session, bill_id: int, payload, operator_id: int, ip: str) -> Bill:
    bill = get_bill(db, bill_id)
    data = payload.model_dump(exclude_unset=True)

    if "patient_id" in data:
        patient = db.scalar(
            select(Patient).where(Patient.id == data["patient_id"], Patient.is_delete == 0)
        )
        if patient is None:
            raise AppException(PATIENT_NOT_FOUND_MESSAGE)

    if "medical_id" in data:
        medical = db.scalar(
            select(MedicalRecord).where(
                MedicalRecord.id == data["medical_id"],
                MedicalRecord.is_delete == 0,
            )
        )
        if medical is None:
            raise AppException(MEDICAL_NOT_FOUND_MESSAGE)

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
    return get_bill(db, bill_id)


def pay_bill(
    db: Session,
    bill_id: int,
    operator_id: int,
    ip: str,
    pay_time: datetime | None = None,
) -> Bill:
    bill = get_bill(db, bill_id)
    if bill.status == PAID_STATUS:
        raise AppException("账单已结算，无需重复操作")
    bill.status = PAID_STATUS
    bill.pay_time = pay_time or datetime.now()
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="修改",
        content=f"账单结算: {bill_id}",
        ip=ip,
    )
    return get_bill(db, bill_id)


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
