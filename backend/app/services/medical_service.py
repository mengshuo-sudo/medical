from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.models import Bill, Doctor, MedicalRecord, Patient
from app.services.log_service import write_log
from app.services.pagination import paginate


def list_medicals(
    db: Session,
    page: int,
    page_size: int,
    keyword: str | None = None,
    patient_id: int | None = None,
    patient_name: str | None = None,
    doctor_id: int | None = None,
    visit_date=None,
):
    stmt = select(MedicalRecord).where(MedicalRecord.is_delete == 0)
    if patient_id:
        stmt = stmt.where(MedicalRecord.patient_id == patient_id)
    if patient_name:
        stmt = stmt.join(Patient, Patient.id == MedicalRecord.patient_id).where(
            Patient.is_delete == 0,
            Patient.name.like(f"%{patient_name}%"),
        )
    if doctor_id:
        stmt = stmt.where(MedicalRecord.doctor_id == doctor_id)
    if visit_date is not None:
        stmt = stmt.where(func.date(MedicalRecord.visit_date) == visit_date)
    if keyword:
        like = f"%{keyword}%"
        stmt = stmt.where(
            or_(
                MedicalRecord.main_complaint.like(like),
                MedicalRecord.diagnosis.like(like),
            )
        )
    stmt = stmt.order_by(MedicalRecord.id.desc())
    return paginate(db, stmt, page, page_size)


def get_medical(db: Session, medical_id: int) -> MedicalRecord:
    medical = db.scalar(
        select(MedicalRecord).where(MedicalRecord.id == medical_id, MedicalRecord.is_delete == 0)
    )
    if medical is None:
        raise AppException("病历不存在")
    return medical


def create_medical(db: Session, payload, operator_id: int, ip: str) -> MedicalRecord:
    patient = db.scalar(
        select(Patient).where(Patient.id == payload.patient_id, Patient.is_delete == 0)
    )
    if patient is None:
        raise AppException("患者不存在")

    doctor = db.scalar(select(Doctor).where(Doctor.id == payload.doctor_id, Doctor.is_delete == 0))
    if doctor is None:
        raise AppException("医生不存在")

    medical_fields = payload.model_dump(
        exclude={"register_fee", "check_fee", "medicine_fee", "treat_fee"}
    )
    medical = MedicalRecord(**medical_fields)
    db.add(medical)
    db.flush()
    db.refresh(medical)

    total = (
        payload.register_fee + payload.check_fee + payload.medicine_fee + payload.treat_fee
    )
    bill = Bill(
        patient_id=payload.patient_id,
        medical_id=medical.id,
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
        content=f"新增病历: {medical.id}",
        ip=ip,
    )
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="新增",
        content=f"新增账单: {bill.id}",
        ip=ip,
    )
    return medical


def update_medical(db: Session, medical_id: int, payload, operator_id: int, ip: str) -> MedicalRecord:
    medical = get_medical(db, medical_id)
    data = payload.model_dump(exclude_unset=True)

    if "patient_id" in data:
        patient = db.scalar(
            select(Patient).where(Patient.id == data["patient_id"], Patient.is_delete == 0)
        )
        if patient is None:
            raise AppException("患者不存在")

    if "doctor_id" in data:
        doctor = db.scalar(
            select(Doctor).where(Doctor.id == data["doctor_id"], Doctor.is_delete == 0)
        )
        if doctor is None:
            raise AppException("医生不存在")

    fee_keys = {"register_fee", "check_fee", "medicine_fee", "treat_fee"}
    medical_data = {k: v for k, v in data.items() if k not in fee_keys}
    for key, value in medical_data.items():
        setattr(medical, key, value)

    has_fee_update = any(key in data for key in fee_keys)
    if has_fee_update:
        bill = db.scalar(
            select(Bill).where(Bill.medical_id == medical_id, Bill.is_delete == 0)
        )
        if bill is None:
            raise AppException("账单不存在")
        if "register_fee" in data:
            bill.register_fee = data["register_fee"]
        if "check_fee" in data:
            bill.check_fee = data["check_fee"]
        if "medicine_fee" in data:
            bill.medicine_fee = data["medicine_fee"]
        if "treat_fee" in data:
            bill.treat_fee = data["treat_fee"]
        bill.total_money = bill.register_fee + bill.check_fee + bill.medicine_fee + bill.treat_fee

    write_log(
        db=db,
        user_id=operator_id,
        operate_type="修改",
        content=f"修改病历: {medical_id}",
        ip=ip,
    )
    return medical


def delete_medical(db: Session, medical_id: int, operator_id: int, ip: str) -> None:
    medical = get_medical(db, medical_id)
    medical.is_delete = 1
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="删除",
        content=f"删除病历: {medical_id}",
        ip=ip,
    )
