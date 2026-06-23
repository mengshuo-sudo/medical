from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class CheckBase(BaseModel):
    medical_id: int = Field(ge=1)
    check_item: str = Field(min_length=1, max_length=100)
    result: str = Field(min_length=1, max_length=2000)
    check_doctor: str = Field(min_length=1, max_length=50)
    check_time: datetime


class CheckCreate(CheckBase):
    pass


class CheckUpdate(BaseModel):
    medical_id: int | None = Field(default=None, ge=1)
    check_item: str | None = Field(default=None, min_length=1, max_length=100)
    result: str | None = Field(default=None, min_length=1, max_length=2000)
    check_doctor: str | None = Field(default=None, min_length=1, max_length=50)
    check_time: datetime | None = None


class CheckOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    medical_id: int
    patient_id: int | None = None
    patient_name: str = ""
    doctor_id: int | None = None
    doctor_name: str = ""
    visit_date: date | None = None
    check_item: str
    result: str
    check_doctor: str
    check_time: datetime
    create_time: datetime
    update_time: datetime


class CheckReport(BaseModel):
    check: CheckOut
