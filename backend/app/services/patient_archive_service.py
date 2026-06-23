from __future__ import annotations

import mimetypes
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import AppException
from app.models import MedicalRecord, Patient, PatientHistoryCase, PatientHistoryFile
from app.services.log_service import write_log
from app.services.pagination import paginate


PATIENT_NOT_FOUND_MESSAGE = "患者不存在"
HISTORY_CASE_NOT_FOUND_MESSAGE = "历史病历不存在"
HISTORY_FILE_NOT_FOUND_MESSAGE = "附件不存在"
DOCTOR_PATIENT_SCOPE_MESSAGE = "医生仅可操作本人负责或接诊的患者档案"


def _ensure_patient(db: Session, patient_id: int) -> Patient:
    patient = db.scalar(select(Patient).where(Patient.id == patient_id, Patient.is_delete == 0))
    if patient is None:
        raise AppException(PATIENT_NOT_FOUND_MESSAGE)
    return patient


def _ensure_doctor_patient(db: Session, patient_id: int, doctor_id: int | None = None) -> Patient:
    patient = _ensure_patient(db, patient_id)
    if doctor_id is None:
        return patient

    owned = patient.responsible_doctor_id == doctor_id or db.scalar(
        select(MedicalRecord.id).where(
            MedicalRecord.patient_id == patient_id,
            MedicalRecord.doctor_id == doctor_id,
            MedicalRecord.is_delete == 0,
        )
    )
    if not owned:
        raise AppException(DOCTOR_PATIENT_SCOPE_MESSAGE)
    return patient


def list_history_cases(
    db: Session,
    patient_id: int,
    page: int,
    page_size: int,
    keyword: str | None = None,
    doctor_id: int | None = None,
):
    _ensure_doctor_patient(db=db, patient_id=patient_id, doctor_id=doctor_id)
    stmt = (
        select(PatientHistoryCase)
        .where(
            PatientHistoryCase.patient_id == patient_id,
            PatientHistoryCase.is_delete == 0,
        )
        .order_by(PatientHistoryCase.visit_date.desc(), PatientHistoryCase.id.desc())
    )
    if keyword:
        like = f"%{keyword}%"
        stmt = stmt.where(
            or_(
                PatientHistoryCase.hospital.like(like),
                PatientHistoryCase.department.like(like),
                PatientHistoryCase.doctor_name.like(like),
                PatientHistoryCase.diagnosis.like(like),
            )
        )
    return paginate(db, stmt, page, page_size)


def create_history_case(
    db: Session,
    payload,
    operator_id: int,
    ip: str,
    doctor_id: int | None = None,
) -> PatientHistoryCase:
    _ensure_doctor_patient(db=db, patient_id=payload.patient_id, doctor_id=doctor_id)
    item = PatientHistoryCase(**payload.model_dump())
    db.add(item)
    db.flush()
    db.refresh(item)
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="新增",
        content=f"新增历史病历: {item.id}",
        ip=ip,
    )
    return item


def update_history_case(
    db: Session,
    case_id: int,
    payload,
    operator_id: int,
    ip: str,
    doctor_id: int | None = None,
) -> PatientHistoryCase:
    item = db.scalar(
        select(PatientHistoryCase).where(PatientHistoryCase.id == case_id, PatientHistoryCase.is_delete == 0)
    )
    if item is None:
        raise AppException(HISTORY_CASE_NOT_FOUND_MESSAGE)
    _ensure_doctor_patient(db=db, patient_id=item.patient_id, doctor_id=doctor_id)
    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(item, key, value)
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="修改",
        content=f"修改历史病历: {case_id}",
        ip=ip,
    )
    return item


def delete_history_case(
    db: Session,
    case_id: int,
    operator_id: int,
    ip: str,
    doctor_id: int | None = None,
) -> None:
    item = db.scalar(
        select(PatientHistoryCase).where(PatientHistoryCase.id == case_id, PatientHistoryCase.is_delete == 0)
    )
    if item is None:
        raise AppException(HISTORY_CASE_NOT_FOUND_MESSAGE)
    _ensure_doctor_patient(db=db, patient_id=item.patient_id, doctor_id=doctor_id)
    item.is_delete = 1
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="删除",
        content=f"删除历史病历: {case_id}",
        ip=ip,
    )


def list_history_files(db: Session, patient_id: int, doctor_id: int | None = None):
    _ensure_doctor_patient(db=db, patient_id=patient_id, doctor_id=doctor_id)
    stmt = (
        select(PatientHistoryFile)
        .where(
            PatientHistoryFile.patient_id == patient_id,
            PatientHistoryFile.is_delete == 0,
        )
        .order_by(PatientHistoryFile.id.desc())
    )
    return db.scalars(stmt).all()


def _get_upload_root() -> Path:
    root = Path(settings.upload_dir)
    root.mkdir(parents=True, exist_ok=True)
    return root


def _safe_filename(name: str) -> str:
    return Path(name).name


def upload_history_file(
    db: Session,
    patient_id: int,
    file: UploadFile,
    category: str,
    remark: str,
    operator_id: int,
    ip: str,
    doctor_id: int | None = None,
) -> PatientHistoryFile:
    _ensure_doctor_patient(db=db, patient_id=patient_id, doctor_id=doctor_id)

    if file.filename is None:
        raise AppException("文件名不能为空")

    filename = _safe_filename(file.filename)
    ext = Path(filename).suffix.lower()
    allowed_ext = {".pdf", ".png", ".jpg", ".jpeg"}
    if ext not in allowed_ext:
        raise AppException("仅支持上传 PDF/PNG/JPG 文件")

    content_type = file.content_type or mimetypes.types_map.get(ext, "")
    stored_name = f"{uuid4().hex}{ext}"
    root = _get_upload_root() / "patient_history"
    root.mkdir(parents=True, exist_ok=True)
    save_path = root / stored_name

    content = file.file.read()
    size = len(content)
    if size > 10 * 1024 * 1024:
        raise AppException("文件大小不能超过 10MB")

    save_path.write_bytes(content)

    record = PatientHistoryFile(
        patient_id=patient_id,
        original_name=filename,
        stored_name=str(Path("patient_history") / stored_name),
        content_type=content_type,
        size=size,
        category=category or "",
        remark=remark or "",
    )
    db.add(record)
    db.flush()
    db.refresh(record)

    write_log(
        db=db,
        user_id=operator_id,
        operate_type="新增",
        content=f"上传历史病历附件: {record.id}",
        ip=ip,
    )
    return record


def get_history_file(db: Session, file_id: int, doctor_id: int | None = None) -> PatientHistoryFile:
    item = db.scalar(
        select(PatientHistoryFile).where(PatientHistoryFile.id == file_id, PatientHistoryFile.is_delete == 0)
    )
    if item is None:
        raise AppException(HISTORY_FILE_NOT_FOUND_MESSAGE)
    _ensure_doctor_patient(db=db, patient_id=item.patient_id, doctor_id=doctor_id)
    return item


def delete_history_file(
    db: Session,
    file_id: int,
    operator_id: int,
    ip: str,
    doctor_id: int | None = None,
) -> None:
    item = get_history_file(db=db, file_id=file_id, doctor_id=doctor_id)
    item.is_delete = 1
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="删除",
        content=f"删除历史病历附件: {file_id}",
        ip=ip,
    )
