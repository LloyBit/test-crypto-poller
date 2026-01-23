from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Настройки приложения."""
    
    # База данных
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/my_project"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Deribit
    deribit_api_url: str = "https://www.deribit.com/api/v2"

    # Приложение
    debug: bool = False
    app_name: str = "FastAPI Template Service"
    project_name: str = "FastAPI Template"
    api_v1_prefix: str = "/api/v1"

    # Логирование
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"


def get_settings() -> Settings:
    return Settings()

