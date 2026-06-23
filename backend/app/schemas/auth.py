from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.validators import validate_phone


class LoginRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=32)

    @field_validator("username")
    @classmethod
    def strip_username(cls, value: str) -> str:
        return value.strip()


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=32)
    real_name: str = Field(min_length=1, max_length=50)
    phone: str = Field(min_length=11, max_length=11)
    role: str = Field(default="doctor", min_length=1, max_length=20)

    @field_validator("username")
    @classmethod
    def strip_register_username(cls, value: str) -> str:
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


class UserProfile(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    real_name: str
    role: str
    phone: str
    status: str
    doctor_id: int | None = None
