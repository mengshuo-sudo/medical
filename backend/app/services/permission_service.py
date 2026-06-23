from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.models import Doctor, SysUser


DOCTOR_PROFILE_NOT_BOUND_MESSAGE = "当前账号未绑定医生档案"


def get_doctor_id_by_user(db: Session, user: SysUser) -> int | None:
    if user.role != "doctor":
        return None
    if user.binding_status == "unbound":
        raise AppException(DOCTOR_PROFILE_NOT_BOUND_MESSAGE)

    doctor = None
    if user.doctor_id is not None:
        doctor = db.scalar(select(Doctor).where(Doctor.id == user.doctor_id, Doctor.is_delete == 0))

    if doctor is None:
        doctor = db.scalar(select(Doctor).where(Doctor.is_delete == 0, Doctor.phone == user.phone))
        if doctor is not None:
            user.doctor_id = doctor.id

    if doctor is None:
        raise AppException(DOCTOR_PROFILE_NOT_BOUND_MESSAGE)
    return doctor.id


def ensure_doctor_self_only(target_doctor_id: int | None, current_doctor_id: int | None) -> None:
    if current_doctor_id is None:
        return
    if target_doctor_id is None or target_doctor_id != current_doctor_id:
        raise AppException("医生仅可操作本人业务数据")
