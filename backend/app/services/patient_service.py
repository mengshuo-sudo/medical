from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.models import Bill, CheckRecord, Doctor, MedicalRecord, Patient, PatientHistory
from app.services.log_service import write_log
from app.services.pagination import paginate


PATIENT_NOT_FOUND_MESSAGE = "患者不存在"
PATIENT_DUPLICATE_MESSAGE = "手机号或身份证号已存在"
DOCTOR_PATIENT_SCOPE_MESSAGE = "医生仅可查看本人负责或接诊的患者"
PATIENT_DELETE_FORBIDDEN_MESSAGE = "存在病历/账单/检验记录，禁止删除"
RESPONSIBLE_DOCTOR_NOT_FOUND_MESSAGE = "责任医生不存在"


def _attach_doctor_fields(items: list[Patient], doctor_map: dict[int, Doctor]) -> None:
    for item in items:
      doctor = doctor_map.get(item.responsible_doctor_id or 0)
      setattr(item, "responsible_doctor_name", doctor.real_name if doctor else None)
      setattr(item, "responsible_doctor_department", doctor.department if doctor else None)


def _load_doctor_map(db: Session, items: list[Patient]) -> dict[int, Doctor]:
    doctor_ids = {item.responsible_doctor_id for item in items if item.responsible_doctor_id}
    if not doctor_ids:
      return {}
    doctors = db.scalars(
        select(Doctor).where(
            Doctor.id.in_(doctor_ids),
            Doctor.is_delete == 0,
        )
    ).all()
    return {doctor.id: doctor for doctor in doctors}


def _ensure_responsible_doctor(db: Session, doctor_id: int | None) -> int | None:
    if doctor_id is None:
        return None
    exists = db.scalar(select(Doctor.id).where(Doctor.id == doctor_id, Doctor.is_delete == 0))
    if exists is None:
        raise AppException(RESPONSIBLE_DOCTOR_NOT_FOUND_MESSAGE)
    return doctor_id


def _doctor_has_patient_access(db: Session, patient_id: int, doctor_id: int) -> bool:
    patient = db.scalar(
        select(Patient).where(
            Patient.id == patient_id,
            Patient.is_delete == 0,
        )
    )
    if patient is None:
        return False

    if patient.responsible_doctor_id == doctor_id:
        return True

    if db.scalar(
        select(MedicalRecord.id).where(
            MedicalRecord.patient_id == patient_id,
            MedicalRecord.doctor_id == doctor_id,
            MedicalRecord.is_delete == 0,
        )
    ):
        return True

    return False


def _patient_list_stmt(
    keyword: str | None = None,
    name: str | None = None,
    phone: str | None = None,
    id_card: str | None = None,
    doctor_id: int | None = None,
):
    stmt = select(Patient).where(Patient.is_delete == 0)
    if doctor_id is not None:
        stmt = stmt.outerjoin(
            MedicalRecord,
            (MedicalRecord.patient_id == Patient.id) & (MedicalRecord.is_delete == 0),
        ).where(
            or_(
                Patient.responsible_doctor_id == doctor_id,
                MedicalRecord.doctor_id == doctor_id,
            )
        )
    if keyword:
        like = f"%{keyword}%"
        stmt = stmt.where(
            or_(
                Patient.name.like(like),
                Patient.phone.like(like),
                Patient.id_card.like(like),
            )
        )
    if name:
        stmt = stmt.where(Patient.name.like(f"%{name}%"))
    if phone:
        stmt = stmt.where(Patient.phone.like(f"%{phone}%"))
    if id_card:
        stmt = stmt.where(Patient.id_card.like(f"%{id_card}%"))
    return stmt.distinct().order_by(Patient.id.desc())


def list_patients(
    db: Session,
    page: int,
    page_size: int,
    keyword: str | None = None,
    name: str | None = None,
    phone: str | None = None,
    id_card: str | None = None,
    doctor_id: int | None = None,
):
    stmt = _patient_list_stmt(
        keyword=keyword,
        name=name,
        phone=phone,
        id_card=id_card,
        doctor_id=doctor_id,
    )
    total, items = paginate(db, stmt, page, page_size)
    doctor_map = _load_doctor_map(db, items)
    _attach_doctor_fields(items, doctor_map)
    return total, items


def export_patients(
    db: Session,
    keyword: str | None = None,
    name: str | None = None,
    phone: str | None = None,
    id_card: str | None = None,
    doctor_id: int | None = None,
) -> list[Patient]:
    stmt = _patient_list_stmt(
        keyword=keyword,
        name=name,
        phone=phone,
        id_card=id_card,
        doctor_id=doctor_id,
    )
    items = db.scalars(stmt).all()
    doctor_map = _load_doctor_map(db, items)
    _attach_doctor_fields(items, doctor_map)
    return items


def get_patient_detail(db: Session, patient_id: int):
    patient = db.scalar(select(Patient).where(Patient.id == patient_id, Patient.is_delete == 0))
    if patient is None:
        raise AppException(PATIENT_NOT_FOUND_MESSAGE)

    doctor_map = _load_doctor_map(db, [patient])
    _attach_doctor_fields([patient], doctor_map)

    history = db.scalar(
        select(PatientHistory).where(
            PatientHistory.patient_id == patient_id,
            PatientHistory.is_delete == 0,
        )
    )
    return patient, history


def get_patient_detail_for_doctor(db: Session, patient_id: int, doctor_id: int | None = None):
    patient, history = get_patient_detail(db, patient_id)
    if doctor_id is not None and not _doctor_has_patient_access(db, patient_id, doctor_id):
        raise AppException(DOCTOR_PATIENT_SCOPE_MESSAGE)
    return patient, history


def create_patient(
    db: Session,
    payload,
    operator_id: int,
    ip: str,
    doctor_id: int | None = None,
) -> Patient:
    exists = db.scalar(
        select(Patient.id).where(
            Patient.is_delete == 0,
            or_(Patient.phone == payload.phone, Patient.id_card == payload.id_card),
        )
    )
    if exists is not None:
        raise AppException(PATIENT_DUPLICATE_MESSAGE)

    data = payload.model_dump()
    responsible_doctor_id = data.get("responsible_doctor_id")
    if doctor_id is not None:
        responsible_doctor_id = doctor_id
    responsible_doctor_id = _ensure_responsible_doctor(db, responsible_doctor_id)
    data["responsible_doctor_id"] = responsible_doctor_id

    patient = Patient(
        **data,
        creator_doctor_id=doctor_id,
    )
    db.add(patient)
    db.flush()
    db.refresh(patient)
    doctor_map = _load_doctor_map(db, [patient])
    _attach_doctor_fields([patient], doctor_map)
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="新增",
        content=f"新增患者: {patient.id}",
        ip=ip,
    )
    return patient


def update_patient(
    db: Session,
    patient_id: int,
    payload,
    operator_id: int,
    ip: str,
    current_doctor_id: int | None = None,
) -> Patient:
    patient = db.scalar(select(Patient).where(Patient.id == patient_id, Patient.is_delete == 0))
    if patient is None:
        raise AppException(PATIENT_NOT_FOUND_MESSAGE)

    if current_doctor_id is not None and patient.responsible_doctor_id != current_doctor_id:
        raise AppException(DOCTOR_PATIENT_SCOPE_MESSAGE)

    data = payload.model_dump(exclude_unset=True)
    if "phone" in data or "id_card" in data:
        conditions = [Patient.is_delete == 0, Patient.id != patient_id]
        if "phone" in data and data["phone"]:
            conditions.append(Patient.phone == data["phone"])
        if "id_card" in data and data["id_card"]:
            conditions.append(Patient.id_card == data["id_card"])
        conflict = db.scalar(select(Patient.id).where(*conditions))
        if conflict is not None:
            raise AppException(PATIENT_DUPLICATE_MESSAGE)

    if "responsible_doctor_id" in data:
        if current_doctor_id is not None:
            data["responsible_doctor_id"] = current_doctor_id
        else:
            data["responsible_doctor_id"] = _ensure_responsible_doctor(db, data["responsible_doctor_id"])

    for key, value in data.items():
        setattr(patient, key, value)

    doctor_map = _load_doctor_map(db, [patient])
    _attach_doctor_fields([patient], doctor_map)
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="修改",
        content=f"修改患者: {patient_id}",
        ip=ip,
    )
    return patient


def delete_patient(db: Session, patient_id: int, operator_id: int, ip: str) -> None:
    patient = db.scalar(select(Patient).where(Patient.id == patient_id, Patient.is_delete == 0))
    if patient is None:
        raise AppException(PATIENT_NOT_FOUND_MESSAGE)

    has_medical = db.scalar(
        select(MedicalRecord.id).where(
            MedicalRecord.patient_id == patient_id,
            MedicalRecord.is_delete == 0,
        )
    )
    has_bill = db.scalar(select(Bill.id).where(Bill.patient_id == patient_id, Bill.is_delete == 0))
    has_check = db.scalar(
        select(CheckRecord.id)
        .join(MedicalRecord, MedicalRecord.id == CheckRecord.medical_id)
        .where(
            MedicalRecord.patient_id == patient_id,
            MedicalRecord.is_delete == 0,
            CheckRecord.is_delete == 0,
        )
    )
    if has_medical is not None or has_bill is not None or has_check is not None:
        raise AppException(PATIENT_DELETE_FORBIDDEN_MESSAGE)

    patient.is_delete = 1
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="删除",
        content=f"删除患者: {patient_id}",
        ip=ip,
    )


def upsert_history(db: Session, payload, operator_id: int, ip: str) -> PatientHistory:
    patient = db.scalar(select(Patient).where(Patient.id == payload.patient_id, Patient.is_delete == 0))
    if patient is None:
        raise AppException(PATIENT_NOT_FOUND_MESSAGE)

    history = db.scalar(
        select(PatientHistory).where(
            PatientHistory.patient_id == payload.patient_id,
            PatientHistory.is_delete == 0,
        )
    )
    if history is None:
        history = PatientHistory(
            patient_id=payload.patient_id,
            allergy=payload.allergy,
            past_illness=payload.past_illness,
        )
        db.add(history)
        db.flush()
        db.refresh(history)
        operate_type = "新增"
    else:
        history.allergy = payload.allergy
        history.past_illness = payload.past_illness
        operate_type = "修改"

    write_log(
        db=db,
        user_id=operator_id,
        operate_type=operate_type,
        content=f"{operate_type}病史: {payload.patient_id}",
        ip=ip,
    )
    return history
