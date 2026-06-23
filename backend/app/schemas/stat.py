from pydantic import BaseModel


class XYSeries(BaseModel):
    x: list
    y: list
