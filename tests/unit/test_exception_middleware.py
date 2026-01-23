"""Тесты для app.presentation.middleware.exceptions."""
from unittest.mock import MagicMock

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from app.presentation.middleware.exceptions import ExceptionMiddleware


@pytest.fixture
def app_with_middleware():
    """FastAPI приложение с ExceptionMiddleware."""
    app = FastAPI()
    
    @app.get("/success")
    async def success():
        return {"status": "ok"}
    
    @app.get("/http-error")
    async def http_error():
        raise HTTPException(status_code=404, detail="Not found")
    
    @app.get("/generic-error")
    async def generic_error():
        raise ValueError("Something went wrong")
    
    app.add_middleware(ExceptionMiddleware, debug=False)
    return app


@pytest.fixture
def app_with_middleware_debug():
    """FastAPI приложение с ExceptionMiddleware в режиме debug."""
    app = FastAPI()
    
    @app.get("/generic-error")
    async def generic_error():
        raise ValueError("Something went wrong")
    
    app.add_middleware(ExceptionMiddleware, debug=True)
    return app


def test_exception_middleware_success(app_with_middleware):
    """Проверка пропуска успешных запросов."""
    client = TestClient(app_with_middleware)
    response = client.get("/success")
    
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_exception_middleware_http_exception(app_with_middleware):
    """Проверка обработки HTTPException."""
    client = TestClient(app_with_middleware)
    response = client.get("/http-error")
    
    assert response.status_code == 404
    data = response.json()
    # FastAPI может обрабатывать HTTPException до middleware, проверяем стандартный формат
    assert "detail" in data
    assert data["detail"] == "Not found"


def test_exception_middleware_generic_exception(app_with_middleware):
    """Проверка обработки общего исключения (debug=False)."""
    client = TestClient(app_with_middleware)
    response = client.get("/generic-error")
    
    assert response.status_code == 500
    data = response.json()
    assert data["error"] == "Internal Server Error"
    assert data["status_code"] == 500
    assert data["detail"] == "An unexpected error occurred"
    assert data["path"] == "/generic-error"
    assert "traceback" not in data  # В режиме без debug нет traceback


def test_exception_middleware_generic_exception_debug(app_with_middleware_debug):
    """Проверка обработки общего исключения (debug=True)."""
    client = TestClient(app_with_middleware_debug)
    response = client.get("/generic-error")
    
    assert response.status_code == 500
    data = response.json()
    assert data["error"] == "Internal Server Error"
    assert data["status_code"] == 500
    assert "detail" in data
    assert "traceback" in data  # В режиме debug есть traceback


def test_exception_middleware_starlette_http_exception():
    """Проверка обработки StarletteHTTPException."""
    from starlette.exceptions import HTTPException as StarletteHTTPException
    
    app = FastAPI()
    
    @app.get("/starlette-error")
    async def starlette_error():
        raise StarletteHTTPException(status_code=403, detail="Forbidden")
    
    app.add_middleware(ExceptionMiddleware, debug=False)
    client = TestClient(app)
    response = client.get("/starlette-error")
    
    assert response.status_code == 403
    data = response.json()
    # FastAPI может обрабатывать HTTPException до middleware
    assert "detail" in data
    assert data["detail"] == "Forbidden"
