from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import AppException
from app.models import Bill, Doctor, MedicalRecord, Patient
from app.services.log_service import write_log
from app.services.pagination import paginate


MEDICAL_NOT_FOUND_MESSAGE = "病历不存在"
PATIENT_NOT_FOUND_MESSAGE = "患者不存在"
DOCTOR_NOT_FOUND_MESSAGE = "医生不存在"
BILL_NOT_FOUND_MESSAGE = "账单不存在"
UNPAID_STATUS = "未结算"


def _decorate_medicals(items: list[MedicalRecord]) -> None:
    for item in items:
        patient = item.patient
        doctor = item.doctor
        bill = item.bills[0] if item.bills else None

        setattr(item, "patient_name", patient.name if patient else "")
        setattr(item, "doctor_name", doctor.real_name if doctor else "")
        setattr(item, "doctor_department", doctor.department if doctor else "")
        setattr(item, "bill_id", bill.id if bill else None)
        setattr(item, "total_money", bill.total_money if bill else None)
        setattr(item, "bill_status", bill.status if bill else None)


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
    stmt = (
        select(MedicalRecord)
        .options(
            selectinload(MedicalRecord.patient),
            selectinload(MedicalRecord.doctor),
            selectinload(MedicalRecord.bills),
        )
        .where(MedicalRecord.is_delete == 0)
    )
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
                MedicalRecord.treatment_plan.like(like),
                MedicalRecord.doctor_advice.like(like),
            )
        )
    stmt = stmt.order_by(MedicalRecord.id.desc())
    total, items = paginate(db, stmt, page, page_size)
    _decorate_medicals(items)
    return total, items


def get_medical_for_doctor(db: Session, medical_id: int, doctor_id: int | None = None) -> MedicalRecord:
    medical = get_medical(db, medical_id)
    if doctor_id is not None and medical.doctor_id != doctor_id:
        raise AppException("医生仅可查看本人病历")
    return medical


def get_medical(db: Session, medical_id: int) -> MedicalRecord:
    medical = db.scalar(
        select(MedicalRecord)
        .options(
            selectinload(MedicalRecord.patient),
            selectinload(MedicalRecord.doctor),
            selectinload(MedicalRecord.bills),
        )
        .where(MedicalRecord.id == medical_id, MedicalRecord.is_delete == 0)
    )
    if medical is None:
        raise AppException(MEDICAL_NOT_FOUND_MESSAGE)
    _decorate_medicals([medical])
    return medical


def create_medical(db: Session, payload, operator_id: int, ip: str) -> MedicalRecord:
    patient = db.scalar(
        select(Patient).where(Patient.id == payload.patient_id, Patient.is_delete == 0)
    )
    if patient is None:
        raise AppException(PATIENT_NOT_FOUND_MESSAGE)

    doctor = db.scalar(select(Doctor).where(Doctor.id == payload.doctor_id, Doctor.is_delete == 0))
    if doctor is None:
        raise AppException(DOCTOR_NOT_FOUND_MESSAGE)

    medical_fields = payload.model_dump(
        exclude={"register_fee", "check_fee", "medicine_fee", "treat_fee"}
    )
    medical = MedicalRecord(**medical_fields)
    db.add(medical)
    db.flush()
    db.refresh(medical)

    total_money = (
        payload.register_fee + payload.check_fee + payload.medicine_fee + payload.treat_fee
    )
    bill = Bill(
        patient_id=payload.patient_id,
        medical_id=medical.id,
        register_fee=payload.register_fee,
        check_fee=payload.check_fee,
        medicine_fee=payload.medicine_fee,
        treat_fee=payload.treat_fee,
        total_money=total_money,
        status=UNPAID_STATUS,
    )
    db.add(bill)
    db.flush()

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
    return get_medical(db, medical.id)


def create_medical_for_doctor(
    db: Session,
    payload,
    operator_id: int,
    ip: str,
    doctor_id: int | None = None,
) -> MedicalRecord:
    if doctor_id is not None and payload.doctor_id != doctor_id:
        raise AppException("医生仅可创建本人病历")
    return create_medical(db=db, payload=payload, operator_id=operator_id, ip=ip)


def update_medical(db: Session, medical_id: int, payload, operator_id: int, ip: str) -> MedicalRecord:
    medical = get_medical(db, medical_id)
    data = payload.model_dump(exclude_unset=True)

    if "patient_id" in data:
        patient = db.scalar(
            select(Patient).where(Patient.id == data["patient_id"], Patient.is_delete == 0)
        )
        if patient is None:
            raise AppException(PATIENT_NOT_FOUND_MESSAGE)

    if "doctor_id" in data:
        doctor = db.scalar(
            select(Doctor).where(Doctor.id == data["doctor_id"], Doctor.is_delete == 0)
        )
        if doctor is None:
            raise AppException(DOCTOR_NOT_FOUND_MESSAGE)

    fee_keys = {"register_fee", "check_fee", "medicine_fee", "treat_fee"}
    medical_data = {key: value for key, value in data.items() if key not in fee_keys}
    for key, value in medical_data.items():
        setattr(medical, key, value)

    if any(key in data for key in fee_keys):
        bill = db.scalar(select(Bill).where(Bill.medical_id == medical_id, Bill.is_delete == 0))
        if bill is None:
            raise AppException(BILL_NOT_FOUND_MESSAGE)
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
    return get_medical(db, medical_id)


def update_medical_for_doctor(
    db: Session,
    medical_id: int,
    payload,
    operator_id: int,
    ip: str,
    doctor_id: int | None = None,
) -> MedicalRecord:
    medical = get_medical_for_doctor(db, medical_id, doctor_id)
    data = payload.model_dump(exclude_unset=True)
    if doctor_id is not None and "doctor_id" in data and data["doctor_id"] != doctor_id:
        raise AppException("医生仅可修改本人病历")
    return update_medical(
        db=db,
        medical_id=medical.id,
        payload=payload,
        operator_id=operator_id,
        ip=ip,
    )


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
