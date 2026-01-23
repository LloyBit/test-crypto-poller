"""Тесты для app.config."""
import os
from unittest.mock import patch

import pytest

from app.config import Settings, get_settings


def test_settings_defaults():
    """Проверка дефолтных значений Settings."""
    settings = Settings()
    
    assert settings.database_url == "postgresql+asyncpg://postgres:postgres@localhost:5432/my_project"
    assert settings.deribit_api_url == "https://www.deribit.com/api/v2"
    assert settings.debug is False
    assert settings.app_name == "FastAPI Template Service"
    assert settings.project_name == "FastAPI Template"
    assert settings.api_v1_prefix == "/api/v1"
    assert settings.log_level == "INFO"


def test_settings_from_env():
    """Проверка загрузки настроек из переменных окружения."""
    with patch.dict(os.environ, {
        "DATABASE_URL": "postgresql+asyncpg://test:test@localhost:5432/test_db",
        "DEBUG": "true",
        "APP_NAME": "Test App",
    }):
        settings = Settings()
        
        assert settings.database_url == "postgresql+asyncpg://test:test@localhost:5432/test_db"
        assert settings.debug is True
        assert settings.app_name == "Test App"


def test_get_settings():
    """Проверка функции get_settings."""
    settings = get_settings()
    assert isinstance(settings, Settings)
