from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.models import Doctor, DoctorSchedule
from app.services.log_service import write_log
from app.services.pagination import paginate


def list_doctors(
    db: Session,
    page: int,
    page_size: int,
    keyword: str | None = None,
    real_name: str | None = None,
    department: str | None = None,
    title: str | None = None,
):
    stmt = select(Doctor).where(Doctor.is_delete == 0)
    if keyword:
        like = f"%{keyword}%"
        stmt = stmt.where(
            or_(
                Doctor.real_name.like(like),
                Doctor.phone.like(like),
                Doctor.department.like(like),
                Doctor.title.like(like),
            )
        )
    if real_name:
        stmt = stmt.where(Doctor.real_name.like(f"%{real_name}%"))
    if department:
        stmt = stmt.where(Doctor.department.like(f"%{department}%"))
    if title:
        stmt = stmt.where(Doctor.title.like(f"%{title}%"))
    stmt = stmt.order_by(Doctor.id.desc())
    return paginate(db, stmt, page, page_size)


def create_doctor(db: Session, payload, operator_id: int, ip: str) -> Doctor:
    exists = db.scalar(
        select(Doctor.id).where(Doctor.is_delete == 0, Doctor.phone == payload.phone)
    )
    if exists is not None:
        raise AppException("手机号已存在")

    doctor = Doctor(**payload.model_dump())
    db.add(doctor)
    db.flush()
    db.refresh(doctor)
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="新增",
        content=f"新增医生: {doctor.id}",
        ip=ip,
    )
    return doctor


def update_doctor(db: Session, doctor_id: int, payload, operator_id: int, ip: str) -> Doctor:
    doctor = db.scalar(select(Doctor).where(Doctor.id == doctor_id, Doctor.is_delete == 0))
    if doctor is None:
        raise AppException("医生不存在")

    data = payload.model_dump(exclude_unset=True)
    if "phone" in data and data["phone"]:
        conflict = db.scalar(
            select(Doctor.id).where(
                Doctor.is_delete == 0,
                Doctor.id != doctor_id,
                Doctor.phone == data["phone"],
            )
        )
        if conflict is not None:
            raise AppException("手机号已存在")

    for key, value in data.items():
        setattr(doctor, key, value)

    write_log(
        db=db,
        user_id=operator_id,
        operate_type="修改",
        content=f"修改医生: {doctor_id}",
        ip=ip,
    )
    return doctor


def delete_doctor(db: Session, doctor_id: int, operator_id: int, ip: str) -> None:
    doctor = db.scalar(select(Doctor).where(Doctor.id == doctor_id, Doctor.is_delete == 0))
    if doctor is None:
        raise AppException("医生不存在")

    doctor.is_delete = 1
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="删除",
        content=f"删除医生: {doctor_id}",
        ip=ip,
    )


def list_schedules(
    db: Session,
    page: int,
    page_size: int,
    doctor_id: int | None = None,
    duty_date=None,
    department: str | None = None,
):
    stmt = select(DoctorSchedule).where(DoctorSchedule.is_delete == 0)
    if doctor_id:
        stmt = stmt.where(DoctorSchedule.doctor_id == doctor_id)
    if duty_date is not None:
        stmt = stmt.where(DoctorSchedule.duty_date == duty_date)
    if department:
        doctor_ids = db.scalars(
            select(Doctor.id).where(
                Doctor.is_delete == 0,
                Doctor.department.like(f"%{department}%"),
            )
        ).all()
        if not doctor_ids:
            stmt = stmt.where(DoctorSchedule.id == -1)
        else:
            stmt = stmt.where(DoctorSchedule.doctor_id.in_(doctor_ids))
    stmt = stmt.order_by(DoctorSchedule.id.desc())
    return paginate(db, stmt, page, page_size)


def create_schedule(db: Session, payload, operator_id: int, ip: str) -> DoctorSchedule:
    doctor = db.scalar(select(Doctor).where(Doctor.id == payload.doctor_id, Doctor.is_delete == 0))
    if doctor is None:
        raise AppException("医生不存在")

    conflict = db.scalar(
        select(DoctorSchedule.id).where(
            DoctorSchedule.is_delete == 0,
            DoctorSchedule.doctor_id == payload.doctor_id,
            DoctorSchedule.duty_date == payload.duty_date,
            DoctorSchedule.duty_period == payload.duty_period,
        )
    )
    if conflict is not None:
        raise AppException("排班冲突：同一医生同一天时段不可重复排班")

    schedule = DoctorSchedule(**payload.model_dump())
    db.add(schedule)
    try:
        db.flush()
    except IntegrityError:
        raise AppException("排班冲突：同一医生同一天时段不可重复排班")
    db.refresh(schedule)
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="新增",
        content=f"新增排班: {schedule.id}",
        ip=ip,
    )
    return schedule


def update_schedule(
    db: Session,
    schedule_id: int,
    payload,
    operator_id: int,
    ip: str,
) -> DoctorSchedule:
    schedule = db.scalar(
        select(DoctorSchedule).where(
            DoctorSchedule.id == schedule_id,
            DoctorSchedule.is_delete == 0,
        )
    )
    if schedule is None:
        raise AppException("排班不存在")

    data = payload.model_dump(exclude_unset=True)
    doctor_id = data.get("doctor_id", schedule.doctor_id)
    duty_date = data.get("duty_date", schedule.duty_date)
    duty_period = data.get("duty_period", schedule.duty_period)
    if "doctor_id" in data:
        doctor = db.scalar(select(Doctor).where(Doctor.id == doctor_id, Doctor.is_delete == 0))
        if doctor is None:
            raise AppException("医生不存在")

    conflict = db.scalar(
        select(DoctorSchedule.id).where(
            DoctorSchedule.is_delete == 0,
            DoctorSchedule.id != schedule_id,
            DoctorSchedule.doctor_id == doctor_id,
            DoctorSchedule.duty_date == duty_date,
            DoctorSchedule.duty_period == duty_period,
        )
    )
    if conflict is not None:
        raise AppException("排班冲突：同一医生同一天时段不可重复排班")

    for key, value in data.items():
        setattr(schedule, key, value)

    try:
        db.flush()
    except IntegrityError:
        raise AppException("排班冲突：同一医生同一天时段不可重复排班")

    write_log(
        db=db,
        user_id=operator_id,
        operate_type="修改",
        content=f"修改排班: {schedule_id}",
        ip=ip,
    )
    return schedule


def delete_schedule(db: Session, schedule_id: int, operator_id: int, ip: str) -> None:
    schedule = db.scalar(
        select(DoctorSchedule).where(
            DoctorSchedule.id == schedule_id,
            DoctorSchedule.is_delete == 0,
        )
    )
    if schedule is None:
        raise AppException("排班不存在")

    schedule.is_delete = 1
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="删除",
        content=f"取消排班: {schedule_id}",
        ip=ip,
    )
