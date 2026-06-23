from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Bill, Doctor, MedicalRecord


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
