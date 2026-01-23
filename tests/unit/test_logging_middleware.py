"""Тесты для app.presentation.middleware.logger."""
from unittest.mock import MagicMock

import pytest
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

from app.presentation.middleware.logger import LoggingMiddleware


@pytest.fixture
def app_with_logging_middleware():
    """FastAPI приложение с LoggingMiddleware."""
    app = FastAPI()
    
    @app.get("/test")
    async def test_endpoint():
        return {"message": "test"}
    
    @app.get("/error")
    async def error_endpoint():
        raise ValueError("Test error")
    
    app.add_middleware(LoggingMiddleware)
    return app


def test_logging_middleware_success(app_with_logging_middleware):
    """Проверка добавления заголовков при успешном запросе."""
    client = TestClient(app_with_logging_middleware)
    response = client.get("/test")
    
    assert response.status_code == 200
    assert "X-Request-ID" in response.headers
    assert "X-Process-Time" in response.headers
    
    request_id = response.headers["X-Request-ID"]
    assert len(request_id) > 0  # UUID должен быть непустым
    
    process_time = float(response.headers["X-Process-Time"])
    assert process_time >= 0


def test_logging_middleware_error(app_with_logging_middleware):
    """Проверка логирования при ошибке."""
    client = TestClient(app_with_logging_middleware)
    
    # TestClient по умолчанию не поднимает исключения, middleware должен обработать
    # Но если исключение не обработано, TestClient поднимет его
    # Проверяем, что запрос приводит к ошибке (middleware должен логировать)
    with pytest.raises(ValueError):
        client.get("/error")




def test_logging_middleware_process_time(app_with_logging_middleware):
    """Проверка корректности вычисления времени обработки."""
    client = TestClient(app_with_logging_middleware)
    response = client.get("/test")
    
    process_time = float(response.headers["X-Process-Time"])
    # Время должно быть положительным и разумным (меньше секунды для простого запроса)
    assert 0 <= process_time < 1.0
