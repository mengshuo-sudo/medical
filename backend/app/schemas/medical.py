from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class MedicalBase(BaseModel):
    patient_id: int = Field(ge=1)
    doctor_id: int = Field(ge=1)
    main_complaint: str = Field(min_length=1, max_length=2000)
    diagnosis: str = Field(min_length=1, max_length=2000)
    treatment_plan: str = Field(min_length=1, max_length=2000)
    doctor_advice: str = Field(min_length=1, max_length=2000)
    visit_date: date


class MedicalCreate(MedicalBase):
    register_fee: float = Field(default=0, ge=0)
    check_fee: float = Field(default=0, ge=0)
    medicine_fee: float = Field(default=0, ge=0)
    treat_fee: float = Field(default=0, ge=0)


class MedicalUpdate(BaseModel):
    patient_id: int | None = Field(default=None, ge=1)
    doctor_id: int | None = Field(default=None, ge=1)
    main_complaint: str | None = Field(default=None, min_length=1, max_length=2000)
    diagnosis: str | None = Field(default=None, min_length=1, max_length=2000)
    treatment_plan: str | None = Field(default=None, min_length=1, max_length=2000)
    doctor_advice: str | None = Field(default=None, min_length=1, max_length=2000)
    visit_date: date | None = None
    register_fee: float | None = Field(default=None, ge=0)
    check_fee: float | None = Field(default=None, ge=0)
    medicine_fee: float | None = Field(default=None, ge=0)
    treat_fee: float | None = Field(default=None, ge=0)


class MedicalOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    patient_name: str = ""
    doctor_id: int
    doctor_name: str = ""
    doctor_department: str = ""
    main_complaint: str
    diagnosis: str
    treatment_plan: str
    doctor_advice: str
    visit_date: date
    bill_id: int | None = None
    total_money: float | None = None
    bill_status: str | None = None
    create_time: datetime
    update_time: datetime


class MedicalPrintData(BaseModel):
    medical: MedicalOut
