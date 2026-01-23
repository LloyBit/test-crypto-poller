"""Общие фикстуры для тестов."""
from unittest.mock import AsyncMock, MagicMock
from typing import AsyncGenerator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.presentation.api import router
from app.dependencies import get_price_service
from app.application.services.price_service import PriceService


@pytest.fixture
def mock_price_service() -> PriceService:
    """Мок сервиса для price."""
    service = MagicMock(spec=PriceService)
    return service


@pytest.fixture
def app(mock_price_service: PriceService) -> FastAPI:
    """FastAPI приложение с переопределенными зависимостями."""
    app = FastAPI()
    app.include_router(router)
    
    # Переопределяем зависимость get_price_service
    app.dependency_overrides[get_price_service] = lambda: mock_price_service
    
    return app


@pytest.fixture
def client(app: FastAPI) -> TestClient:
    """TestClient для тестирования API."""
    return TestClient(app)
