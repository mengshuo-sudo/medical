from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class BillCreate(BaseModel):
    patient_id: int = Field(ge=1)
    medical_id: int = Field(ge=1)
    register_fee: float = Field(default=0, ge=0)
    check_fee: float = Field(default=0, ge=0)
    medicine_fee: float = Field(default=0, ge=0)
    treat_fee: float = Field(default=0, ge=0)


class BillUpdate(BaseModel):
    register_fee: float | None = Field(default=None, ge=0)
    check_fee: float | None = Field(default=None, ge=0)
    medicine_fee: float | None = Field(default=None, ge=0)
    treat_fee: float | None = Field(default=None, ge=0)
    status: str | None = Field(default=None, min_length=1, max_length=20)


class BillPayRequest(BaseModel):
    status: str | None = Field(default="已结算", min_length=1, max_length=20)
    pay_time: datetime | None = None


class BillOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    medical_id: int
    register_fee: float
    check_fee: float
    medicine_fee: float
    treat_fee: float
    total_money: float
    status: str
    pay_time: datetime | None
    create_time: datetime
    update_time: datetime
