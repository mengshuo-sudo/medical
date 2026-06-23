from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import AppException
from app.models import CheckRecord, MedicalRecord, Patient
from app.services.log_service import write_log
from app.services.pagination import paginate


CHECK_NOT_FOUND_MESSAGE = "检查检验记录不存在"
MEDICAL_NOT_FOUND_MESSAGE = "病历不存在"


def _decorate_checks(items: list[CheckRecord]) -> None:
    for item in items:
        medical = item.medical_record
        patient = medical.patient if medical else None
        doctor = medical.doctor if medical else None

        setattr(item, "patient_id", patient.id if patient else None)
        setattr(item, "patient_name", patient.name if patient else "")
        setattr(item, "doctor_id", doctor.id if doctor else None)
        setattr(item, "doctor_name", doctor.real_name if doctor else "")
        setattr(item, "visit_date", medical.visit_date if medical else None)


def list_checks(
    db: Session,
    page: int,
    page_size: int,
    medical_id: int | None = None,
    patient_name: str | None = None,
    check_date=None,
    doctor_id: int | None = None,
):
    stmt = (
        select(CheckRecord)
        .join(MedicalRecord, MedicalRecord.id == CheckRecord.medical_id)
        .join(Patient, Patient.id == MedicalRecord.patient_id)
        .options(
            selectinload(CheckRecord.medical_record).selectinload(MedicalRecord.patient),
            selectinload(CheckRecord.medical_record).selectinload(MedicalRecord.doctor),
        )
        .where(CheckRecord.is_delete == 0, MedicalRecord.is_delete == 0, Patient.is_delete == 0)
    )
    if medical_id:
        stmt = stmt.where(CheckRecord.medical_id == medical_id)
    if doctor_id is not None:
        stmt = stmt.where(MedicalRecord.doctor_id == doctor_id)
    if patient_name:
        stmt = stmt.where(Patient.name.like(f"%{patient_name}%"))
    if check_date is not None:
        stmt = stmt.where(func.date(CheckRecord.check_time) == check_date)
    stmt = stmt.order_by(CheckRecord.id.desc())
    total, items = paginate(db, stmt, page, page_size)
    _decorate_checks(items)
    return total, items


def _get_medical(db: Session, medical_id: int) -> MedicalRecord:
    medical = db.scalar(
        select(MedicalRecord).where(
            MedicalRecord.id == medical_id,
            MedicalRecord.is_delete == 0,
        )
    )
    if medical is None:
        raise AppException(MEDICAL_NOT_FOUND_MESSAGE)
    return medical


def _get_medical_for_doctor(db: Session, medical_id: int, doctor_id: int | None = None) -> MedicalRecord:
    medical = _get_medical(db, medical_id)
    if doctor_id is not None and medical.doctor_id != doctor_id:
        raise AppException("医生仅可操作本人病历下的检查检验")
    return medical


def create_check(db: Session, payload, operator_id: int, ip: str) -> CheckRecord:
    _get_medical(db, payload.medical_id)

    record = CheckRecord(**payload.model_dump())
    db.add(record)
    db.flush()
    db.refresh(record)
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="新增",
        content=f"新增检查检验: {record.id}",
        ip=ip,
    )
    return get_report(db, record.id)


def create_check_for_doctor(
    db: Session,
    payload,
    operator_id: int,
    ip: str,
    doctor_id: int | None = None,
) -> CheckRecord:
    _get_medical_for_doctor(db, payload.medical_id, doctor_id)
    return create_check(db=db, payload=payload, operator_id=operator_id, ip=ip)


def update_check(
    db: Session,
    check_id: int,
    payload,
    operator_id: int,
    ip: str,
) -> CheckRecord:
    record = db.scalar(
        select(CheckRecord).where(CheckRecord.id == check_id, CheckRecord.is_delete == 0)
    )
    if record is None:
        raise AppException(CHECK_NOT_FOUND_MESSAGE)

    data = payload.model_dump(exclude_unset=True)
    if "medical_id" in data:
        _get_medical(db, data["medical_id"])
    for key, value in data.items():
        setattr(record, key, value)
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="修改",
        content=f"修改检查检验: {check_id}",
        ip=ip,
    )
    return get_report(db, check_id)


def update_check_for_doctor(
    db: Session,
    check_id: int,
    payload,
    operator_id: int,
    ip: str,
    doctor_id: int | None = None,
) -> CheckRecord:
    record = get_report(db, check_id)
    if doctor_id is not None and record.doctor_id != doctor_id:
        raise AppException("医生仅可修改本人检查检验")
    data = payload.model_dump(exclude_unset=True)
    if doctor_id is not None and "medical_id" in data:
        _get_medical_for_doctor(db, data["medical_id"], doctor_id)
    return update_check(
        db=db,
        check_id=check_id,
        payload=payload,
        operator_id=operator_id,
        ip=ip,
    )


def get_report_for_doctor(db: Session, check_id: int, doctor_id: int | None = None) -> CheckRecord:
    record = get_report(db, check_id)
    if doctor_id is not None and record.doctor_id != doctor_id:
        raise AppException("医生仅可查看本人检查检验")
    return record


def get_report(db: Session, check_id: int) -> CheckRecord:
    record = db.scalar(
        select(CheckRecord)
        .options(
            selectinload(CheckRecord.medical_record).selectinload(MedicalRecord.patient),
            selectinload(CheckRecord.medical_record).selectinload(MedicalRecord.doctor),
        )
        .where(CheckRecord.id == check_id, CheckRecord.is_delete == 0)
    )
    if record is None:
        raise AppException(CHECK_NOT_FOUND_MESSAGE)
    _decorate_checks([record])
    return record
