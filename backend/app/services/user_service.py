from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.core.security import md5_hash, verify_password
from app.models import Doctor, SysUser
from app.services.log_service import write_log
from app.services.pagination import paginate


USER_NOT_FOUND_MESSAGE = "用户不存在"
USERNAME_EXISTS_MESSAGE = "用户名已存在"
PHONE_EXISTS_MESSAGE = "手机号已存在"
LAST_ADMIN_DELETE_MESSAGE = "至少保留一个管理员账号"
SELF_DELETE_MESSAGE = "不能删除当前登录账号"
PUBLIC_REGISTER_ROLE_MESSAGE = "公开注册仅支持医生账号"
DISABLED_USER_LOGIN_MESSAGE = "账号已停用，请联系管理员"
PASSWORD_MISMATCH_MESSAGE = "原密码错误"

DEFAULT_DOCTOR_DEPARTMENT = "待分配科室"
DEFAULT_DOCTOR_TITLE = "待完善职称"
DEFAULT_DOCTOR_WORK_YEAR = 0
ACCOUNT_ENABLED = "enabled"
BINDING_BOUND = "bound"
BINDING_UNBOUND = "unbound"


def list_users(
    db: Session,
    page: int,
    page_size: int,
    keyword: str | None = None,
    role: str | None = None,
):
    stmt = select(SysUser).where(SysUser.is_delete == 0)
    if keyword:
        like = f"%{keyword}%"
        stmt = stmt.where(
            or_(
                SysUser.username.like(like),
                SysUser.real_name.like(like),
                SysUser.phone.like(like),
            )
        )
    if role:
        stmt = stmt.where(SysUser.role == role)
    stmt = stmt.order_by(SysUser.id.desc())
    return paginate(db, stmt, page, page_size)


def get_user(db: Session, user_id: int) -> SysUser:
    user = db.scalar(select(SysUser).where(SysUser.id == user_id, SysUser.is_delete == 0))
    if user is None:
        raise AppException(USER_NOT_FOUND_MESSAGE)
    return user


def ensure_user_enabled(user: SysUser) -> None:
    if user.status != ACCOUNT_ENABLED:
        raise AppException(DISABLED_USER_LOGIN_MESSAGE, code=401)


def _ensure_unique_fields(
    db: Session,
    username: str | None = None,
    phone: str | None = None,
    exclude_user_id: int | None = None,
) -> None:
    if username:
        stmt = select(SysUser.id).where(SysUser.is_delete == 0, SysUser.username == username)
        if exclude_user_id is not None:
            stmt = stmt.where(SysUser.id != exclude_user_id)
        if db.scalar(stmt) is not None:
            raise AppException(USERNAME_EXISTS_MESSAGE)
    if phone:
        stmt = select(SysUser.id).where(SysUser.is_delete == 0, SysUser.phone == phone)
        if exclude_user_id is not None:
            stmt = stmt.where(SysUser.id != exclude_user_id)
        if db.scalar(stmt) is not None:
            raise AppException(PHONE_EXISTS_MESSAGE)


def _get_doctor_by_phone(db: Session, phone: str) -> Doctor | None:
    return db.scalar(select(Doctor).where(Doctor.is_delete == 0, Doctor.phone == phone))


def _get_doctor_by_id(db: Session, doctor_id: int | None) -> Doctor | None:
    if doctor_id is None:
        return None
    return db.scalar(select(Doctor).where(Doctor.id == doctor_id, Doctor.is_delete == 0))


def _bind_user_to_doctor(user: SysUser, doctor: Doctor | None) -> None:
    if doctor is None:
        return
    user.doctor_id = doctor.id
    user.binding_status = BINDING_BOUND
    if hasattr(doctor, "user_id"):
        doctor.user_id = user.id


def _create_default_doctor_profile(db: Session, *, real_name: str, phone: str) -> Doctor:
    doctor = Doctor(
        real_name=real_name,
        department=DEFAULT_DOCTOR_DEPARTMENT,
        title=DEFAULT_DOCTOR_TITLE,
        phone=phone,
        work_year=DEFAULT_DOCTOR_WORK_YEAR,
    )
    db.add(doctor)
    db.flush()
    return doctor


def ensure_doctor_profile_for_user(db: Session, user: SysUser) -> None:
    if user.role != "doctor":
        doctor = _get_doctor_by_id(db, user.doctor_id)
        if doctor is not None and hasattr(doctor, "user_id") and doctor.user_id == user.id:
            doctor.user_id = None
        user.doctor_id = None
        user.binding_status = BINDING_UNBOUND
        return

    if user.binding_status == BINDING_UNBOUND:
        user.doctor_id = None
        return

    doctor = _get_doctor_by_id(db, user.doctor_id)
    if doctor is None:
        doctor = _get_doctor_by_phone(db, user.phone)
    if doctor is None:
        doctor = _create_default_doctor_profile(db, real_name=user.real_name, phone=user.phone)

    _bind_user_to_doctor(user, doctor)
    if doctor.phone != user.phone:
        doctor.phone = user.phone
    if doctor.real_name != user.real_name:
        doctor.real_name = user.real_name


def create_user(db: Session, payload, operator_id: int, ip: str) -> SysUser:
    data = payload.model_dump()
    _ensure_unique_fields(db, username=data["username"], phone=data["phone"])
    user = SysUser(
        username=data["username"],
        password=md5_hash(data["password"]),
        real_name=data["real_name"],
        role=data["role"],
        phone=data["phone"],
        status=ACCOUNT_ENABLED,
        binding_status=BINDING_BOUND,
    )
    db.add(user)
    db.flush()
    ensure_doctor_profile_for_user(db, user)
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="新增",
        content=f"新增用户: {user.username}",
        ip=ip,
    )
    return user


def update_user(db: Session, user_id: int, payload, operator_id: int, ip: str) -> SysUser:
    user = get_user(db, user_id)
    old_role = user.role
    old_phone = user.phone
    old_doctor_id = user.doctor_id

    data = payload.model_dump(exclude_unset=True)
    _ensure_unique_fields(
        db,
        username=data.get("username"),
        phone=data.get("phone"),
        exclude_user_id=user_id,
    )

    if "password" in data and data["password"]:
        data["password"] = md5_hash(data["password"])

    for key, value in data.items():
        setattr(user, key, value)

    if user.role == "doctor":
        doctor = _get_doctor_by_id(db, old_doctor_id) or _get_doctor_by_phone(db, old_phone)
        if doctor is not None:
            if old_phone != user.phone:
                doctor.phone = user.phone
            if doctor.real_name != user.real_name:
                doctor.real_name = user.real_name
        if old_role != "doctor":
            user.binding_status = BINDING_BOUND
        ensure_doctor_profile_for_user(db, user)
    elif old_role == "doctor":
        doctor = _get_doctor_by_id(db, old_doctor_id)
        if doctor is not None and hasattr(doctor, "user_id") and doctor.user_id == user.id:
            doctor.user_id = None
        user.doctor_id = None
        user.binding_status = BINDING_UNBOUND

    write_log(
        db=db,
        user_id=operator_id,
        operate_type="修改",
        content=f"修改用户: {user.username}",
        ip=ip,
    )
    return user


def delete_user(db: Session, user_id: int, operator_id: int, ip: str) -> None:
    user = get_user(db, user_id)
    if user.id == operator_id:
        raise AppException(SELF_DELETE_MESSAGE)
    if user.role == "admin":
        admin_count = len(
            db.scalars(
                select(SysUser).where(SysUser.is_delete == 0, SysUser.role == "admin")
            ).all()
        )
        if admin_count <= 1:
            raise AppException(LAST_ADMIN_DELETE_MESSAGE)
    doctor = _get_doctor_by_id(db, user.doctor_id)
    if doctor is not None and hasattr(doctor, "user_id") and doctor.user_id == user.id:
        doctor.user_id = None
    user.is_delete = 1
    write_log(
        db=db,
        user_id=operator_id,
        operate_type="删除",
        content=f"删除用户: {user.username}",
        ip=ip,
    )


def get_current_user_profile(db: Session, current_user: SysUser) -> SysUser:
    user = get_user(db, current_user.id)
    ensure_doctor_profile_for_user(db, user)
    doctor = _get_doctor_by_id(db, user.doctor_id)
    setattr(user, "doctor_profile", doctor if user.role == "doctor" else None)
    return user


def update_current_user_profile(db: Session, current_user: SysUser, payload, ip: str) -> SysUser:
    user = get_user(db, current_user.id)
    data = payload.model_dump()
    _ensure_unique_fields(db, phone=data["phone"], exclude_user_id=user.id)

    old_phone = user.phone
    user.real_name = data["real_name"]
    user.phone = data["phone"]
    ensure_doctor_profile_for_user(db, user)

    doctor = _get_doctor_by_id(db, user.doctor_id)
    if doctor is not None:
        if doctor.real_name != user.real_name:
            doctor.real_name = user.real_name
        if old_phone != user.phone or doctor.phone != user.phone:
            doctor.phone = user.phone

    setattr(user, "doctor_profile", doctor if user.role == "doctor" else None)
    write_log(
        db=db,
        user_id=user.id,
        operate_type="修改",
        content=f"修改个人信息: {user.username}",
        ip=ip,
    )
    return user


def change_current_user_password(db: Session, current_user: SysUser, payload, ip: str) -> None:
    user = get_user(db, current_user.id)
    if not verify_password(payload.old_password, user.password):
        raise AppException(PASSWORD_MISMATCH_MESSAGE)

    user.password = md5_hash(payload.new_password)
    write_log(
        db=db,
        user_id=user.id,
        operate_type="修改",
        content=f"修改密码: {user.username}",
        ip=ip,
    )


def register_user(db: Session, payload, ip: str) -> SysUser:
    data = payload.model_dump()
    if data["role"] != "doctor":
        raise AppException(PUBLIC_REGISTER_ROLE_MESSAGE)
    _ensure_unique_fields(db, username=data["username"], phone=data["phone"])
    user = SysUser(
        username=data["username"],
        password=md5_hash(data["password"]),
        real_name=data["real_name"],
        role="doctor",
        phone=data["phone"],
        status=ACCOUNT_ENABLED,
        binding_status=BINDING_BOUND,
    )
    db.add(user)
    db.flush()
    ensure_doctor_profile_for_user(db, user)
    write_log(
        db=db,
        user_id=user.id,
        operate_type="注册",
        content=f"注册账号: {user.username}",
        ip=ip,
    )
    return user
