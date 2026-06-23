from pydantic import BaseModel


class DashboardSummary(BaseModel):
    patient_total: int
    doctor_total: int
    record_total: int
    unpaid_bill_total: int
    today_visit_total: int
    today_income: float


class XYSeries(BaseModel):
    x: list
    y: list
