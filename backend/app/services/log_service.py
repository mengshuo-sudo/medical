from sqlalchemy.orm import Session

from app.models import OperationLog


def write_log(
    db: Session,
    user_id: int,
    operate_type: str,
    content: str,
    ip: str,
) -> None:
    db.add(
        OperationLog(
            user_id=user_id,
            operate_type=operate_type,
            content=content,
            ip=ip,
        )
    )
