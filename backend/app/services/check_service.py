from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.models import CheckRecord, MedicalRecord
from app.services.log_service import write_log
from app.services.pagination import paginate


def list_checks(
    db: Session,
    page: int,
    page_size: int,
    medical_id: int | None = None,
    check_date=None,
):
    stmt = select(CheckRecord).where(CheckRecord.is_delete == 0)
    if medical_id:
        stmt = stmt.where(CheckRecord.medical_id == medical_id)
    if check_date is not None:
        stmt = stmt.where(func.date(CheckRecord.check_time) == check_date)
    stmt = stmt.order_by(CheckRecord.id.desc())
    return paginate(db, stmt, page, page_size)


def create_check(db: Session, payload, operator_id: int, ip: str) -> CheckRecord:
    medical = db.scalar(
        select(MedicalRecord).where(
            MedicalRecord.id == payload.medical_id,
            MedicalRecord.is_delete == 0,
        )
    )
    if medical is None:
        raise AppException("病历不存在")

    record = CheckRecord(**payload.model_dump())
    db.add(record)
    db.flush()
    db.refresh(record)
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="新增",
        content=f"新增检验: {record.id}",
        ip=ip,
    )
    return record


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
        raise AppException("检验记录不存在")

    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(record, key, value)
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="修改",
        content=f"修改检验: {check_id}",
        ip=ip,
    )
    return record


def get_report(db: Session, check_id: int) -> CheckRecord:
    record = db.scalar(
        select(CheckRecord).where(CheckRecord.id == check_id, CheckRecord.is_delete == 0)
    )
    if record is None:
        raise AppException("检验记录不存在")
    return record
