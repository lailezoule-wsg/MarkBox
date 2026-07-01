from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "MarkBox"
    DEBUG: bool = False

    DATABASE_URL: str = "sqlite+aiosqlite:///./markbox.db"

    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    UPLOAD_DIR: str = "uploads"

    # model_config 是 Pydantic 的配置行为，而不是 应用业务配置；
    # 此方式配置参数：数据值无法通过外部变动，属于硬编码
    model_config = {
        "env_file": ".env"
    }

settings = Settings(SECRET_KEY="666888")

