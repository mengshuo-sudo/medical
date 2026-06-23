from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.models import Bill, CheckRecord, MedicalRecord, Patient, PatientHistory
from app.services.log_service import write_log
from app.services.pagination import paginate


def _patient_list_stmt(
    db: Session,
    keyword: str | None = None,
    name: str | None = None,
    phone: str | None = None,
    id_card: str | None = None,
):
    stmt = select(Patient).where(Patient.is_delete == 0)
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
    return stmt.order_by(Patient.id.desc())


def list_patients(
    db: Session,
    page: int,
    page_size: int,
    keyword: str | None = None,
    name: str | None = None,
    phone: str | None = None,
    id_card: str | None = None,
):
    stmt = _patient_list_stmt(
        db=db,
        keyword=keyword,
        name=name,
        phone=phone,
        id_card=id_card,
    )
    return paginate(db, stmt, page, page_size)


def export_patients(
    db: Session,
    keyword: str | None = None,
    name: str | None = None,
    phone: str | None = None,
    id_card: str | None = None,
) -> list[Patient]:
    stmt = _patient_list_stmt(
        db=db,
        keyword=keyword,
        name=name,
        phone=phone,
        id_card=id_card,
    )
    return db.scalars(stmt).all()


def get_patient_detail(db: Session, patient_id: int):
    patient = db.scalar(
        select(Patient).where(Patient.id == patient_id, Patient.is_delete == 0)
    )
    if patient is None:
        raise AppException("患者不存在")

    history = db.scalar(
        select(PatientHistory).where(
            PatientHistory.patient_id == patient_id,
            PatientHistory.is_delete == 0,
        )
    )
    return patient, history


def create_patient(db: Session, payload, operator_id: int, ip: str) -> Patient:
    exists = db.scalar(
        select(Patient.id).where(
            Patient.is_delete == 0,
            or_(Patient.phone == payload.phone, Patient.id_card == payload.id_card),
        )
    )
    if exists is not None:
        raise AppException("手机号或身份证已存在")

    patient = Patient(**payload.model_dump())
    db.add(patient)
    db.flush()
    db.refresh(patient)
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
) -> Patient:
    patient = db.scalar(
        select(Patient).where(Patient.id == patient_id, Patient.is_delete == 0)
    )
    if patient is None:
        raise AppException("患者不存在")

    data = payload.model_dump(exclude_unset=True)
    if "phone" in data or "id_card" in data:
        conditions = [Patient.is_delete == 0, Patient.id != patient_id]
        if "phone" in data and data["phone"]:
            conditions.append(Patient.phone == data["phone"])
        if "id_card" in data and data["id_card"]:
            conditions.append(Patient.id_card == data["id_card"])
        conflict = db.scalar(select(Patient.id).where(*conditions))
        if conflict is not None:
            raise AppException("手机号或身份证已存在")

    for key, value in data.items():
        setattr(patient, key, value)

    write_log(
        db=db,
        user_id=operator_id,
        operate_type="修改",
        content=f"修改患者: {patient_id}",
        ip=ip,
    )
    return patient


def delete_patient(db: Session, patient_id: int, operator_id: int, ip: str) -> None:
    patient = db.scalar(
        select(Patient).where(Patient.id == patient_id, Patient.is_delete == 0)
    )
    if patient is None:
        raise AppException("患者不存在")

    has_medical = db.scalar(
        select(MedicalRecord.id).where(
            MedicalRecord.patient_id == patient_id,
            MedicalRecord.is_delete == 0,
        )
    )
    has_bill = db.scalar(
        select(Bill.id).where(Bill.patient_id == patient_id, Bill.is_delete == 0)
    )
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
        raise AppException("存在病历/账单/检验记录，禁止删除")

    patient.is_delete = 1
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="删除",
        content=f"删除患者: {patient_id}",
        ip=ip,
    )


def upsert_history(db: Session, payload, operator_id: int, ip: str) -> PatientHistory:
    patient = db.scalar(
        select(Patient).where(Patient.id == payload.patient_id, Patient.is_delete == 0)
    )
    if patient is None:
        raise AppException("患者不存在")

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
