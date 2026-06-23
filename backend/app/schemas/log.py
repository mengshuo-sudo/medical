from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class OperationLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    username: str = ""
    real_name: str = ""
    operate_type: str
    content: str
    operate_time: datetime
    ip: str


class LogQueryParams(BaseModel):
    keyword: str | None = None
    user_id: int | None = Field(default=None, ge=1)
    operate_type: str | None = None
    start_date: str | None = None
    end_date: str | None = None
