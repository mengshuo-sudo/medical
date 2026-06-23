from datetime import date

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models import OperationLog, SysUser
from app.services.pagination import paginate


def list_logs(
    db: Session,
    page: int,
    page_size: int,
    keyword: str | None = None,
    user_id: int | None = None,
    operate_type: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
):
    stmt = select(OperationLog).outerjoin(SysUser, SysUser.id == OperationLog.user_id)
    if keyword:
        like = f"%{keyword}%"
        stmt = stmt.where(
            or_(
                OperationLog.content.like(like),
                OperationLog.operate_type.like(like),
                SysUser.username.like(like),
                SysUser.real_name.like(like),
            )
        )
    if user_id:
        stmt = stmt.where(OperationLog.user_id == user_id)
    if operate_type:
        stmt = stmt.where(OperationLog.operate_type == operate_type)
    if start_date is not None:
        stmt = stmt.where(func.date(OperationLog.operate_time) >= start_date)
    if end_date is not None:
        stmt = stmt.where(func.date(OperationLog.operate_time) <= end_date)
    stmt = stmt.order_by(OperationLog.id.desc())
    total, items = paginate(db, stmt, page, page_size)
    if not items:
        return total, items
    user_map = {
        item.id: item
        for item in db.scalars(
            select(SysUser).where(SysUser.id.in_({log.user_id for log in items}))
        ).all()
    }
    for item in items:
        user = user_map.get(item.user_id)
        setattr(item, "username", user.username if user else "")
        setattr(item, "real_name", user.real_name if user else "")
    return total, items
