from fastapi import APIRouter, Depends

from app.core.database import get_db
from app.core.deps import require_doctor_or_admin
from app.core.response import success_response
from app.schemas.stat import DashboardSummary
from app.services import stat_service

router = APIRouter(prefix="/stat", tags=["统计图表"])


@router.get("/summary")
def summary_stat(user=Depends(require_doctor_or_admin), db=Depends(get_db)):
    data = DashboardSummary(**stat_service.dashboard_summary(db=db))
    return success_response(data=data.model_dump())


@router.get("/visit")
def visit_stat(user=Depends(require_doctor_or_admin), db=Depends(get_db)):
    x, y = stat_service.visit_month_stat(db=db)
    return success_response(data={"x": x, "y": y})


@router.get("/department_income")
def department_income_stat(user=Depends(require_doctor_or_admin), db=Depends(get_db)):
    x, y = stat_service.department_income_stat(db=db)
    return success_response(data={"x": x, "y": y})
