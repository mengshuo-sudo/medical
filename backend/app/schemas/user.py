import re
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.validators import validate_phone


PASSWORD_REGEX = re.compile(r"^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d]{6,16}$")


class UserBase(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    real_name: str = Field(min_length=1, max_length=50)
    role: str = Field(min_length=1, max_length=20)
    phone: str = Field(min_length=11, max_length=11)

    @field_validator("username")
    @classmethod
    def strip_username(cls, value: str) -> str:
        return value.strip()

    @field_validator("real_name")
    @classmethod
    def strip_real_name(cls, value: str) -> str:
        return value.strip()

    @field_validator("phone")
    @classmethod
    def check_phone(cls, value: str) -> str:
        return validate_phone(value)

    @field_validator("role")
    @classmethod
    def check_role(cls, value: str) -> str:
        if value not in {"admin", "doctor"}:
            raise ValueError("角色不合法")
        return value


class UserCreate(UserBase):
    password: str = Field(min_length=6, max_length=32)


class UserUpdate(BaseModel):
    username: str | None = Field(default=None, min_length=3, max_length=50)
    real_name: str | None = Field(default=None, min_length=1, max_length=50)
    role: str | None = Field(default=None, min_length=1, max_length=20)
    phone: str | None = Field(default=None, min_length=11, max_length=11)
    password: str | None = Field(default=None, min_length=6, max_length=32)

    @field_validator("username")
    @classmethod
    def strip_username(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return value.strip()

    @field_validator("real_name")
    @classmethod
    def strip_real_name(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return value.strip()

    @field_validator("phone")
    @classmethod
    def check_phone(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return validate_phone(value)

    @field_validator("role")
    @classmethod
    def check_role(cls, value: str | None) -> str | None:
        if value is None:
            return value
        if value not in {"admin", "doctor"}:
            raise ValueError("角色不合法")
        return value


class UserProfileUpdate(BaseModel):
    real_name: str = Field(min_length=2, max_length=10)
    phone: str = Field(min_length=11, max_length=11)

    @field_validator("real_name")
    @classmethod
    def strip_real_name(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2 or len(value) > 10:
            raise ValueError("真实姓名长度需为2到10个字符")
        return value

    @field_validator("phone")
    @classmethod
    def check_phone(cls, value: str) -> str:
        return validate_phone(value)


class PasswordChange(BaseModel):
    old_password: str = Field(min_length=1, max_length=32)
    new_password: str = Field(min_length=6, max_length=16)
    confirm_password: str = Field(min_length=6, max_length=16)

    @field_validator("old_password", "new_password", "confirm_password")
    @classmethod
    def strip_password(cls, value: str) -> str:
        return value.strip()

    @field_validator("new_password")
    @classmethod
    def check_new_password(cls, value: str) -> str:
        if not PASSWORD_REGEX.match(value):
            raise ValueError("密码需为6到16位字母和数字组合")
        return value

    @field_validator("confirm_password")
    @classmethod
    def check_confirm_password(cls, value: str, info) -> str:
        new_password = info.data.get("new_password")
        if new_password and value != new_password:
            raise ValueError("两次输入的新密码不一致")
        return value


class DoctorProfileInfo(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    department: str
    title: str
    work_year: int


class UserProfileDetailOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    real_name: str
    role: str
    phone: str
    status: str
    doctor_id: int | None = None
    doctor_profile: DoctorProfileInfo | None = None
    create_time: datetime
    update_time: datetime


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    real_name: str
    role: str
    phone: str
    status: str
    doctor_id: int | None = None
    create_time: datetime
    update_time: datetime
