from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import OperationLog
from app.services.pagination import paginate


def list_logs(
    db: Session,
    page: int,
    page_size: int,
    user_id: int | None = None,
    operate_type: str | None = None,
    operate_date=None,
):
    stmt = select(OperationLog)
    if user_id:
        stmt = stmt.where(OperationLog.user_id == user_id)
    if operate_type:
        stmt = stmt.where(OperationLog.operate_type == operate_type)
    if operate_date is not None:
        stmt = stmt.where(func.date(OperationLog.operate_time) == operate_date)
    stmt = stmt.order_by(OperationLog.id.desc())
    return paginate(db, stmt, page, page_size)
