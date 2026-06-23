from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = Field(default="医院患者病历综合管理系统", alias="APP_NAME")
    app_env: str = Field(default="dev", alias="APP_ENV")
    app_host: str = Field(default="0.0.0.0", alias="APP_HOST")
    app_port: int = Field(default=8000, alias="APP_PORT")
    app_cors_origins: str = Field(
        default="http://localhost:5173,http://127.0.0.1:5173",
        alias="APP_CORS_ORIGINS",
    )
    secret_key: str = Field(
        default="hospital-medical-record-system-secret-key-2026",
        alias="SECRET_KEY",
    )
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    access_token_expire_minutes: int = Field(
        default=120,
        alias="ACCESS_TOKEN_EXPIRE_MINUTES",
    )
    mysql_host: str = Field(default="127.0.0.1", alias="MYSQL_HOST")
    mysql_port: int = Field(default=3306, alias="MYSQL_PORT")
    mysql_user: str = Field(default="root", alias="MYSQL_USER")
    mysql_password: str = Field(default="123456", alias="MYSQL_PASSWORD")
    mysql_database: str = Field(default="hospital_db", alias="MYSQL_DATABASE")
    mysql_echo: bool = Field(default=False, alias="MYSQL_ECHO")
    init_admin_username: str = Field(default="admin", alias="INIT_ADMIN_USERNAME")
    init_admin_password: str = Field(default="123456", alias="INIT_ADMIN_PASSWORD")
    init_admin_real_name: str = Field(default="系统管理员", alias="INIT_ADMIN_REAL_NAME")
    init_admin_phone: str = Field(default="13800138000", alias="INIT_ADMIN_PHONE")
    upload_dir: str = Field(default="uploads", alias="UPLOAD_DIR")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origins(self) -> list[str]:
        return [item.strip() for item in self.app_cors_origins.split(",") if item.strip()]

    @property
    def database_url(self) -> str:
        return (
            f"mysql+pymysql://{self.mysql_user}:{self.mysql_password}"
            f"@{self.mysql_host}:{self.mysql_port}/{self.mysql_database}?charset=utf8mb4"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
