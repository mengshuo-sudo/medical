from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class OperationLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    operate_type: str
    content: str
    operate_time: datetime
    ip: str


class LogQueryParams(BaseModel):
    user_id: int | None = Field(default=None, ge=1)
    operate_type: str | None = None
    operate_date: str | None = None
