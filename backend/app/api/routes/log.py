from datetime import date

from fastapi import APIRouter, Depends, Query

from app.core.database import get_db
from app.core.deps import require_admin
from app.core.response import success_response
from app.schemas.log import OperationLogOut
from app.services import operation_log_service

router = APIRouter(prefix="/log", tags=["系统操作日志"])


@router.get("")
def list_logs(
    user=Depends(require_admin),
    db=Depends(get_db),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=200),
    user_id: int | None = Query(default=None, ge=1),
    operate_type: str | None = Query(default=None),
    operate_time: date | None = Query(default=None),
):
    total, items = operation_log_service.list_logs(
        db=db,
        page=page,
        page_size=page_size,
        user_id=user_id,
        operate_type=operate_type,
        operate_date=operate_time,
    )
    data = {
        "total": total,
        "list": [OperationLogOut.model_validate(item).model_dump() for item in items],
        "page": page,
        "page_size": page_size,
    }
    return success_response(data=data)
