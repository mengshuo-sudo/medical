from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app.core.response import error_response


class AppException(Exception):
    def __init__(self, msg: str, code: int = 1):
        self.msg = msg
        self.code = code
        super().__init__(msg)


async def app_exception_handler(_: Request, exc: AppException) -> JSONResponse:
    return JSONResponse(status_code=200, content=error_response(code=exc.code, msg=exc.msg))


async def validation_exception_handler(
    _: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    first_error = exc.errors()[0]
    msg = first_error.get("msg", "参数校验失败")
    return JSONResponse(status_code=200, content=error_response(code=1, msg=msg))


async def sqlalchemy_exception_handler(_: Request, exc: SQLAlchemyError) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content=error_response(code=2, msg=f"数据库异常: {exc.__class__.__name__}"),
    )


async def common_exception_handler(_: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content=error_response(code=2, msg=f"服务端异常: {exc.__class__.__name__}"),
    )
