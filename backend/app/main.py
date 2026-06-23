from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from app.api.router import api_router
from app.core.config import settings
from app.core.database import Base, SessionLocal, engine, ensure_database_exists, ensure_runtime_schema
from app.core.exceptions import (
    AppException,
    app_exception_handler,
    common_exception_handler,
    sqlalchemy_exception_handler,
    validation_exception_handler,
)
from app.core.security import md5_hash
from app.models import SysUser


def bootstrap_admin() -> None:
    db = SessionLocal()
    try:
        user = db.scalar(
            select(SysUser).where(
                SysUser.username == settings.init_admin_username,
                SysUser.is_delete == 0,
            )
        )
        if user is None:
            db.add(
                SysUser(
                    username=settings.init_admin_username,
                    password=md5_hash(settings.init_admin_password),
                    real_name=settings.init_admin_real_name,
                    role="admin",
                    phone=settings.init_admin_phone,
                )
            )
            db.commit()
        else:
            changed = False
            if user.role == "admin" and user.password == md5_hash("admin123"):
                user.password = md5_hash(settings.init_admin_password)
                changed = True
            if user.role == "admin" and user.real_name != settings.init_admin_real_name:
                user.real_name = settings.init_admin_real_name
                changed = True
            if user.role == "admin" and user.phone != settings.init_admin_phone:
                user.phone = settings.init_admin_phone
                changed = True
            if changed:
                db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(_: FastAPI):
    ensure_database_exists()
    Base.metadata.create_all(bind=engine)
    ensure_runtime_schema()
    bootstrap_admin()
    yield


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_exception_handler(AppException, app_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(SQLAlchemyError, sqlalchemy_exception_handler)
app.add_exception_handler(Exception, common_exception_handler)


@app.get("/", include_in_schema=False)
async def root() -> RedirectResponse:
    return RedirectResponse(url="http://127.0.0.1:5173/login", status_code=307)


app.include_router(api_router)
