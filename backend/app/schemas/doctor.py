from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.validators import validate_phone


ALLOWED_DUTY_PERIODS = ("上午", "下午", "晚上")


class DoctorBase(BaseModel):
    real_name: str = Field(min_length=1, max_length=50)
    department: str = Field(min_length=1, max_length=50)
    title: str = Field(min_length=1, max_length=50)
    phone: str = Field(min_length=11, max_length=11)
    work_year: int = Field(ge=0, le=80)

    @field_validator("phone")
    @classmethod
    def check_phone(cls, value: str) -> str:
        return validate_phone(value)


class DoctorCreate(DoctorBase):
    pass


class DoctorUpdate(BaseModel):
    real_name: str | None = Field(default=None, min_length=1, max_length=50)
    department: str | None = Field(default=None, min_length=1, max_length=50)
    title: str | None = Field(default=None, min_length=1, max_length=50)
    phone: str | None = Field(default=None, min_length=11, max_length=11)
    work_year: int | None = Field(default=None, ge=0, le=80)

    @field_validator("phone")
    @classmethod
    def check_phone(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return validate_phone(value)


class DoctorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    real_name: str
    department: str
    title: str
    phone: str
    work_year: int
    has_account: bool = False
    account_status: str | None = None
    account_user_id: int | None = None
    create_time: datetime
    update_time: datetime


class ScheduleBase(BaseModel):
    doctor_id: int = Field(ge=1)
    duty_date: date
    duty_period: str = Field(min_length=1, max_length=20)
    room: str = Field(min_length=1, max_length=30)

    @field_validator("duty_period")
    @classmethod
    def check_duty_period(cls, value: str) -> str:
        if value not in ALLOWED_DUTY_PERIODS:
            raise ValueError("值班时段不合法")
        return value

    @field_validator("duty_date")
    @classmethod
    def check_duty_date(cls, value: date) -> date:
        if value < date.today():
            raise ValueError("排班日期不能早于今天")
        return value


class ScheduleCreate(ScheduleBase):
    pass


class ScheduleUpdate(BaseModel):
    doctor_id: int | None = Field(default=None, ge=1)
    duty_date: date | None = None
    duty_period: str | None = Field(default=None, min_length=1, max_length=20)
    room: str | None = Field(default=None, min_length=1, max_length=30)

    @field_validator("duty_period")
    @classmethod
    def check_duty_period(cls, value: str | None) -> str | None:
        if value is None:
            return value
        if value not in ALLOWED_DUTY_PERIODS:
            raise ValueError("值班时段不合法")
        return value

    @field_validator("duty_date")
    @classmethod
    def check_duty_date(cls, value: date | None) -> date | None:
        if value is None:
            return value
        if value < date.today():
            raise ValueError("排班日期不能早于今天")
        return value


class ScheduleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    doctor_id: int
    doctor_name: str
    doctor_department: str
    doctor_title: str
    duty_date: date
    duty_period: str
    room: str
    create_time: datetime
    update_time: datetime


class DoctorWorkbenchOut(BaseModel):
    doctor: DoctorOut
    schedules: list[ScheduleOut]
