from datetime import date

from sqlalchemy import and_, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import AppException
from app.models import Doctor, DoctorSchedule, SysUser
from app.services.log_service import write_log
from app.services.pagination import paginate


DOCTOR_ROLE = "doctor"
ACCOUNT_ENABLED = "enabled"
ACCOUNT_DISABLED = "disabled"
BINDING_BOUND = "bound"
BINDING_UNBOUND = "unbound"

SCHEDULE_CONFLICT_MESSAGE = "排班冲突：同一医生同日同时间段不可重复排班"
DOCTOR_NOT_FOUND_MESSAGE = "医生不存在"
SCHEDULE_NOT_FOUND_MESSAGE = "排班不存在"
DOCTOR_PHONE_EXISTS_MESSAGE = "手机号已存在"
DOCTOR_HAS_ACCOUNT_MESSAGE = "该医生已绑定医生账号，不能直接删除，请先停用或解绑"
DOCTOR_ACCOUNT_NOT_FOUND_MESSAGE = "该医生未绑定医生账号"
DOCTOR_ACCOUNT_ALREADY_DISABLED_MESSAGE = "该医生账号已停用"
DOCTOR_ACCOUNT_ALREADY_ENABLED_MESSAGE = "该医生账号已启用"
DOCTOR_ACCOUNT_UNBIND_FORBIDDEN_MESSAGE = "已接诊的医生档案不能解绑，避免影响历史病历归属"
CURRENT_ACCOUNT_NOT_BOUND_MESSAGE = "当前账号未绑定医生档案"


def _find_bound_doctor_account(db: Session, doctor: Doctor) -> SysUser | None:
    if not doctor.phone:
        return None

    account = db.scalar(
        select(SysUser).where(
            SysUser.is_delete == 0,
            SysUser.role == DOCTOR_ROLE,
            SysUser.doctor_id == doctor.id,
        )
    )
    if account is not None:
        return account

    account = db.scalar(
        select(SysUser).where(
            SysUser.is_delete == 0,
            SysUser.role == DOCTOR_ROLE,
            SysUser.phone == doctor.phone,
            SysUser.binding_status != BINDING_UNBOUND,
        )
    )
    if account is None:
        return None

    if account.doctor_id != doctor.id:
        account.doctor_id = doctor.id
        account.binding_status = BINDING_BOUND

    return account


def _set_doctor_account_flags(db: Session, doctors: list[Doctor]) -> None:
    if not doctors:
        return

    doctor_ids = [doctor.id for doctor in doctors]
    phone_map = {doctor.id: doctor.phone for doctor in doctors if doctor.phone}
    conditions = [SysUser.doctor_id.in_(doctor_ids)]
    if phone_map:
        conditions.append(
            and_(
                SysUser.phone.in_(list(phone_map.values())),
                SysUser.binding_status != BINDING_UNBOUND,
            )
        )

    accounts = db.scalars(
        select(SysUser).where(
            SysUser.is_delete == 0,
            SysUser.role == DOCTOR_ROLE,
            or_(*conditions),
        )
    ).all()

    account_by_doctor_id: dict[int, SysUser] = {}
    for account in accounts:
        if account.doctor_id is not None:
            account_by_doctor_id[account.doctor_id] = account
            continue

        if account.binding_status == BINDING_UNBOUND:
            continue

        for doctor_id, phone in phone_map.items():
            if account.phone == phone:
                account.doctor_id = doctor_id
                account.binding_status = BINDING_BOUND
                account_by_doctor_id[doctor_id] = account
                break

    for doctor in doctors:
        account = account_by_doctor_id.get(doctor.id)
        setattr(doctor, "has_account", account is not None)
        setattr(doctor, "account_status", account.status if account else None)
        setattr(doctor, "account_user_id", account.id if account else None)


def _set_doctor_account_flag(db: Session, doctor: Doctor) -> None:
    _set_doctor_account_flags(db, [doctor])


def _doctor_has_account(db: Session, doctor: Doctor) -> bool:
    return _find_bound_doctor_account(db, doctor) is not None


def _doctor_has_medical_records(db: Session, doctor_id: int) -> bool:
    stmt = select(Doctor.id).join(Doctor.medical_records).where(
        Doctor.id == doctor_id,
        Doctor.is_delete == 0,
    )
    return db.scalar(stmt) is not None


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

    total, items = paginate(db, stmt, page, page_size)
    _set_doctor_account_flags(db, items)
    return total, items


def create_doctor(db: Session, payload, operator_id: int, ip: str) -> Doctor:
    exists = db.scalar(
        select(Doctor.id).where(Doctor.is_delete == 0, Doctor.phone == payload.phone)
    )
    if exists is not None:
        raise AppException(DOCTOR_PHONE_EXISTS_MESSAGE)

    doctor = Doctor(**payload.model_dump())
    db.add(doctor)
    db.flush()
    _find_bound_doctor_account(db, doctor)
    db.refresh(doctor)
    _set_doctor_account_flag(db, doctor)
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
        raise AppException(DOCTOR_NOT_FOUND_MESSAGE)

    data = payload.model_dump(exclude_unset=True)
    old_phone = doctor.phone
    if "phone" in data and data["phone"]:
        conflict = db.scalar(
            select(Doctor.id).where(
                Doctor.is_delete == 0,
                Doctor.id != doctor_id,
                Doctor.phone == data["phone"],
            )
        )
        if conflict is not None:
            raise AppException(DOCTOR_PHONE_EXISTS_MESSAGE)

    for key, value in data.items():
        setattr(doctor, key, value)

    account = _find_bound_doctor_account(db, doctor)
    if account is not None and old_phone != doctor.phone:
        account.phone = doctor.phone
        account.real_name = doctor.real_name

    _set_doctor_account_flag(db, doctor)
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
        raise AppException(DOCTOR_NOT_FOUND_MESSAGE)

    account = _find_bound_doctor_account(db, doctor)
    if account is not None and account.status != ACCOUNT_DISABLED:
        raise AppException(DOCTOR_HAS_ACCOUNT_MESSAGE)

    if account is not None:
        account.doctor_id = None
        account.binding_status = BINDING_UNBOUND

    doctor.is_delete = 1
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="删除",
        content=f"删除医生: {doctor_id}",
        ip=ip,
    )


def disable_doctor_account(db: Session, doctor_id: int, operator_id: int, ip: str) -> Doctor:
    doctor = db.scalar(select(Doctor).where(Doctor.id == doctor_id, Doctor.is_delete == 0))
    if doctor is None:
        raise AppException(DOCTOR_NOT_FOUND_MESSAGE)

    account = _find_bound_doctor_account(db, doctor)
    if account is None:
        raise AppException(DOCTOR_ACCOUNT_NOT_FOUND_MESSAGE)
    if account.status == ACCOUNT_DISABLED:
        raise AppException(DOCTOR_ACCOUNT_ALREADY_DISABLED_MESSAGE)

    account.status = ACCOUNT_DISABLED
    _set_doctor_account_flag(db, doctor)
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="停用",
        content=f"停用医生账号: doctor={doctor_id}, user={account.id}",
        ip=ip,
    )
    return doctor


def enable_doctor_account(db: Session, doctor_id: int, operator_id: int, ip: str) -> Doctor:
    doctor = db.scalar(select(Doctor).where(Doctor.id == doctor_id, Doctor.is_delete == 0))
    if doctor is None:
        raise AppException(DOCTOR_NOT_FOUND_MESSAGE)

    account = _find_bound_doctor_account(db, doctor)
    if account is None:
        raise AppException(DOCTOR_ACCOUNT_NOT_FOUND_MESSAGE)
    if account.status == ACCOUNT_ENABLED:
        raise AppException(DOCTOR_ACCOUNT_ALREADY_ENABLED_MESSAGE)

    account.status = ACCOUNT_ENABLED
    _set_doctor_account_flag(db, doctor)
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="启用",
        content=f"启用医生账号: doctor={doctor_id}, user={account.id}",
        ip=ip,
    )
    return doctor


def unbind_doctor_account(db: Session, doctor_id: int, operator_id: int, ip: str) -> Doctor:
    doctor = db.scalar(select(Doctor).where(Doctor.id == doctor_id, Doctor.is_delete == 0))
    if doctor is None:
        raise AppException(DOCTOR_NOT_FOUND_MESSAGE)

    account = _find_bound_doctor_account(db, doctor)
    if account is None:
        raise AppException(DOCTOR_ACCOUNT_NOT_FOUND_MESSAGE)
    if _doctor_has_medical_records(db, doctor_id):
        raise AppException(DOCTOR_ACCOUNT_UNBIND_FORBIDDEN_MESSAGE)

    account.doctor_id = None
    account.binding_status = BINDING_UNBOUND
    _set_doctor_account_flag(db, doctor)
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="解绑",
        content=f"解绑医生账号: doctor={doctor_id}, user={account.id}",
        ip=ip,
    )
    return doctor


def get_bound_doctor_by_user(db: Session, user: SysUser) -> Doctor | None:
    if user.role != DOCTOR_ROLE:
        return None

    if user.doctor_id is not None:
        doctor = db.scalar(
            select(Doctor).where(Doctor.id == user.doctor_id, Doctor.is_delete == 0)
        )
        if doctor is not None:
            return doctor

    if user.binding_status == BINDING_UNBOUND:
        return None

    doctor = db.scalar(select(Doctor).where(Doctor.is_delete == 0, Doctor.phone == user.phone))
    if doctor is not None:
        user.doctor_id = doctor.id
        user.binding_status = BINDING_BOUND
    return doctor


def get_my_doctor_profile(db: Session, phone: str | None = None, user: SysUser | None = None) -> Doctor:
    doctor = get_bound_doctor_by_user(db, user) if user is not None else None
    if doctor is None and phone:
        doctor = db.scalar(select(Doctor).where(Doctor.is_delete == 0, Doctor.phone == phone))
    if doctor is None:
        raise AppException(CURRENT_ACCOUNT_NOT_BOUND_MESSAGE)
    _set_doctor_account_flag(db, doctor)
    return doctor


def list_schedules(
    db: Session,
    page: int,
    page_size: int,
    doctor_id: int | None = None,
    duty_date: date | None = None,
    department: str | None = None,
):
    stmt = (
        select(DoctorSchedule)
        .join(Doctor, Doctor.id == DoctorSchedule.doctor_id)
        .options(selectinload(DoctorSchedule.doctor))
        .where(DoctorSchedule.is_delete == 0, Doctor.is_delete == 0)
    )
    if doctor_id:
        stmt = stmt.where(DoctorSchedule.doctor_id == doctor_id)
    if duty_date is not None:
        stmt = stmt.where(DoctorSchedule.duty_date == duty_date)
    if department:
        stmt = stmt.where(Doctor.department.like(f"%{department}%"))
    stmt = stmt.order_by(DoctorSchedule.duty_date.desc(), DoctorSchedule.id.desc())
    return paginate(db, stmt, page, page_size)


def list_my_schedules(
    db: Session,
    phone: str,
    page: int,
    page_size: int,
    duty_date: date | None = None,
    user: SysUser | None = None,
):
    doctor = get_my_doctor_profile(db, phone=user.phone if user else phone, user=user)
    return list_schedules(
        db=db,
        page=page,
        page_size=page_size,
        doctor_id=doctor.id,
        duty_date=duty_date,
        department=None,
    )


def create_schedule(db: Session, payload, operator_id: int, ip: str) -> DoctorSchedule:
    doctor = db.scalar(select(Doctor).where(Doctor.id == payload.doctor_id, Doctor.is_delete == 0))
    if doctor is None:
        raise AppException(DOCTOR_NOT_FOUND_MESSAGE)

    conflict = db.scalar(
        select(DoctorSchedule.id).where(
            DoctorSchedule.is_delete == 0,
            DoctorSchedule.doctor_id == payload.doctor_id,
            DoctorSchedule.duty_date == payload.duty_date,
            DoctorSchedule.duty_period == payload.duty_period,
        )
    )
    if conflict is not None:
        raise AppException(SCHEDULE_CONFLICT_MESSAGE)

    schedule = DoctorSchedule(**payload.model_dump())
    db.add(schedule)
    try:
        db.flush()
    except IntegrityError as exc:
        raise AppException(SCHEDULE_CONFLICT_MESSAGE) from exc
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
        raise AppException(SCHEDULE_NOT_FOUND_MESSAGE)

    data = payload.model_dump(exclude_unset=True)
    doctor_id = data.get("doctor_id", schedule.doctor_id)
    duty_date = data.get("duty_date", schedule.duty_date)
    duty_period = data.get("duty_period", schedule.duty_period)

    if "doctor_id" in data:
        doctor = db.scalar(select(Doctor).where(Doctor.id == doctor_id, Doctor.is_delete == 0))
        if doctor is None:
            raise AppException(DOCTOR_NOT_FOUND_MESSAGE)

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
        raise AppException(SCHEDULE_CONFLICT_MESSAGE)

    for key, value in data.items():
        setattr(schedule, key, value)

    try:
        db.flush()
    except IntegrityError as exc:
        raise AppException(SCHEDULE_CONFLICT_MESSAGE) from exc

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
        raise AppException(SCHEDULE_NOT_FOUND_MESSAGE)

    schedule.is_delete = 1
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="删除",
        content=f"取消排班: {schedule_id}",
        ip=ip,
    )
