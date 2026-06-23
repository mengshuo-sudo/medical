from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.validators import validate_id_card, validate_phone


class PatientBase(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    age: int = Field(ge=0, le=150)
    gender: str = Field(min_length=1, max_length=10)
    id_card: str = Field(min_length=18, max_length=18)
    phone: str = Field(min_length=11, max_length=11)
    address: str = Field(min_length=1, max_length=255)
    responsible_doctor_id: int | None = Field(default=None, ge=1)

    @field_validator("phone")
    @classmethod
    def check_phone(cls, value: str) -> str:
        return validate_phone(value)

    @field_validator("id_card")
    @classmethod
    def check_id_card(cls, value: str) -> str:
        return validate_id_card(value)


class PatientCreate(PatientBase):
    pass


class PatientUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=50)
    age: int | None = Field(default=None, ge=0, le=150)
    gender: str | None = Field(default=None, min_length=1, max_length=10)
    id_card: str | None = Field(default=None, min_length=18, max_length=18)
    phone: str | None = Field(default=None, min_length=11, max_length=11)
    address: str | None = Field(default=None, min_length=1, max_length=255)
    responsible_doctor_id: int | None = Field(default=None, ge=1)

    @field_validator("phone")
    @classmethod
    def check_phone(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return validate_phone(value)

    @field_validator("id_card")
    @classmethod
    def check_id_card(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return validate_id_card(value)


class PatientOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    age: int
    gender: str
    id_card: str
    phone: str
    address: str
    responsible_doctor_id: int | None = None
    responsible_doctor_name: str | None = None
    responsible_doctor_department: str | None = None
    create_time: datetime
    update_time: datetime


class PatientHistoryUpsert(BaseModel):
    patient_id: int = Field(ge=1)
    allergy: str = Field(default="", max_length=2000)
    past_illness: str = Field(default="", max_length=2000)


class PatientHistoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    allergy: str
    past_illness: str
    create_time: datetime
    update_time: datetime


class PatientDetail(BaseModel):
    patient: PatientOut
    history: PatientHistoryOut | None = None


class PatientHistoryCaseBase(BaseModel):
    patient_id: int = Field(ge=1)
    visit_date: date
    hospital: str = Field(default="", max_length=100)
    department: str = Field(default="", max_length=50)
    doctor_name: str = Field(default="", max_length=50)
    diagnosis: str = Field(default="", max_length=2000)
    treatment: str = Field(default="", max_length=2000)
    medicine: str = Field(default="", max_length=2000)
    note: str = Field(default="", max_length=2000)


class PatientHistoryCaseCreate(PatientHistoryCaseBase):
    pass


class PatientHistoryCaseUpdate(BaseModel):
    visit_date: date | None = None
    hospital: str | None = Field(default=None, max_length=100)
    department: str | None = Field(default=None, max_length=50)
    doctor_name: str | None = Field(default=None, max_length=50)
    diagnosis: str | None = Field(default=None, max_length=2000)
    treatment: str | None = Field(default=None, max_length=2000)
    medicine: str | None = Field(default=None, max_length=2000)
    note: str | None = Field(default=None, max_length=2000)


class PatientHistoryCaseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    visit_date: date
    hospital: str
    department: str
    doctor_name: str
    diagnosis: str
    treatment: str
    medicine: str
    note: str
    create_time: datetime
    update_time: datetime


class PatientHistoryFileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    original_name: str
    content_type: str
    size: int
    category: str
    remark: str
    create_time: datetime
    update_time: datetime
