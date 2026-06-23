from contextlib import contextmanager
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings


class Base(DeclarativeBase):
    pass


engine = create_engine(
    settings.database_url,
    echo=settings.mysql_echo,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def ensure_database_exists() -> None:
    server_url = (
        f"mysql+pymysql://{settings.mysql_user}:{settings.mysql_password}"
        f"@{settings.mysql_host}:{settings.mysql_port}/?charset=utf8mb4"
    )
    server_engine = create_engine(server_url, pool_pre_ping=True)
    try:
        with server_engine.connect() as conn:
            conn.execute(
                text(
                    f"CREATE DATABASE IF NOT EXISTS `{settings.mysql_database}` "
                    "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
                )
            )
            conn.commit()
    finally:
        server_engine.dispose()


def ensure_runtime_schema() -> None:
    inspector = inspect(engine)

    if inspector.has_table("sys_user"):
        columns = {column["name"] for column in inspector.get_columns("sys_user")}
        with engine.begin() as conn:
            if "status" not in columns:
                conn.execute(
                    text(
                        "ALTER TABLE `sys_user` "
                        "ADD COLUMN `status` VARCHAR(20) NOT NULL DEFAULT 'enabled'"
                    )
                )
            if "doctor_id" not in columns:
                conn.execute(
                    text(
                        "ALTER TABLE `sys_user` "
                        "ADD COLUMN `doctor_id` BIGINT NULL"
                    )
                )
            if "binding_status" not in columns:
                conn.execute(
                    text(
                        "ALTER TABLE `sys_user` "
                        "ADD COLUMN `binding_status` VARCHAR(20) NOT NULL DEFAULT 'bound'"
                    )
                )

    if inspector.has_table("doctor"):
        columns = {column["name"] for column in inspector.get_columns("doctor")}
        with engine.begin() as conn:
            if "user_id" not in columns:
                conn.execute(
                    text(
                        "ALTER TABLE `doctor` "
                        "ADD COLUMN `user_id` BIGINT NULL"
                    )
                )

    if inspector.has_table("patient"):
        columns = {column["name"] for column in inspector.get_columns("patient")}
        with engine.begin() as conn:
            if "creator_doctor_id" not in columns:
                conn.execute(
                    text(
                        "ALTER TABLE `patient` "
                        "ADD COLUMN `creator_doctor_id` BIGINT NULL"
                    )
                )
            if "responsible_doctor_id" not in columns:
                conn.execute(
                    text(
                        "ALTER TABLE `patient` "
                        "ADD COLUMN `responsible_doctor_id` BIGINT NULL"
                    )
                )


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def transactional(db):
    try:
        yield
        db.commit()
    except Exception:
        db.rollback()
        raise
