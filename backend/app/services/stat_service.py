from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Bill, Doctor, MedicalRecord, Patient


def bill_revenue_stat(db: Session, type_: str):
    if type_ == "day":
        key_expr = func.date(Bill.pay_time)
    else:
        key_expr = func.date_format(Bill.pay_time, "%Y-%m")

    rows = db.execute(
        select(key_expr.label("k"), func.sum(Bill.total_money).label("v"))
        .where(Bill.is_delete == 0, Bill.status == "已结算", Bill.pay_time.is_not(None))
        .group_by(key_expr)
        .order_by(key_expr)
    ).all()
    x = [str(r.k) for r in rows]
    y = [float(r.v or 0) for r in rows]
    return x, y


def visit_month_stat(db: Session):
    key_expr = func.date_format(MedicalRecord.visit_date, "%Y-%m")
    rows = db.execute(
        select(key_expr.label("k"), func.count(MedicalRecord.id).label("v"))
        .where(MedicalRecord.is_delete == 0)
        .group_by(key_expr)
        .order_by(key_expr)
    ).all()
    x = [str(r.k) for r in rows]
    y = [int(r.v or 0) for r in rows]
    return x, y


def department_income_stat(db: Session):
    rows = db.execute(
        select(Doctor.department.label("k"), func.sum(Bill.total_money).label("v"))
        .join(MedicalRecord, MedicalRecord.id == Bill.medical_id)
        .join(Doctor, Doctor.id == MedicalRecord.doctor_id)
        .where(Bill.is_delete == 0, Bill.status == "已结算")
        .group_by(Doctor.department)
        .order_by(func.sum(Bill.total_money).desc())
    ).all()
    x = [str(r.k) for r in rows]
    y = [float(r.v or 0) for r in rows]
    return x, y


def dashboard_summary(db: Session) -> dict:
    today = date.today()
    patient_total = db.scalar(
        select(func.count()).select_from(Patient).where(Patient.is_delete == 0)
    ) or 0
    doctor_total = db.scalar(
        select(func.count()).select_from(Doctor).where(Doctor.is_delete == 0)
    ) or 0
    record_total = db.scalar(
        select(func.count()).select_from(MedicalRecord).where(MedicalRecord.is_delete == 0)
    ) or 0
    unpaid_bill_total = db.scalar(
        select(func.count()).select_from(Bill).where(Bill.is_delete == 0, Bill.status != "已结算")
    ) or 0
    today_visit_total = db.scalar(
        select(func.count()).select_from(MedicalRecord).where(
            MedicalRecord.is_delete == 0,
            MedicalRecord.visit_date == today,
        )
    ) or 0
    today_income = db.scalar(
        select(func.sum(Bill.total_money)).where(
            Bill.is_delete == 0,
            Bill.status == "已结算",
            func.date(Bill.pay_time) == today,
        )
    ) or 0
    return {
        "patient_total": int(patient_total),
        "doctor_total": int(doctor_total),
        "record_total": int(record_total),
        "unpaid_bill_total": int(unpaid_bill_total),
        "today_visit_total": int(today_visit_total),
        "today_income": float(today_income),
    }
