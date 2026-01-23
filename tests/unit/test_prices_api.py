"""Тесты для app.presentation.api.prices."""
from datetime import date
from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi.testclient import TestClient

from app.infrastructure.db.postgres.schemas import PriceTick


@pytest.fixture
def sample_price_ticks():
    """Примеры записей PriceTick для тестов."""
    return [
        PriceTick(id=1, ticker="btc_usd", price=50000.0, timestamp=1609459200),
        PriceTick(id=2, ticker="btc_usd", price=51000.0, timestamp=1609545600),
        PriceTick(id=3, ticker="eth_usd", price=2000.0, timestamp=1609459200),
    ]


def test_get_all_success(client: TestClient, mock_price_service: MagicMock, sample_price_ticks):
    """Проверка успешного получения всех цен по ticker."""
    mock_price_service.get_all_prices = AsyncMock(return_value=[sample_price_ticks[0], sample_price_ticks[1]])
    
    response = client.get("/api/v1/prices/", params={"ticker": "btc_usd"})
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["ticker"] == "btc_usd"
    assert data[0]["price"] == 50000.0
    assert data[0]["timestamp"] == 1609459200
    mock_price_service.get_all_prices.assert_called_once_with("btc_usd")


def test_get_all_missing_ticker(client: TestClient):
    """Проверка 422 при отсутствии параметра ticker."""
    response = client.get("/api/v1/prices/")
    
    assert response.status_code == 422


def test_get_latest_success(client: TestClient, mock_price_service: MagicMock, sample_price_ticks):
    """Проверка успешного получения последней цены."""
    mock_price_service.get_latest_price = AsyncMock(return_value=sample_price_ticks[1])
    
    response = client.get("/api/v1/prices/latest", params={"ticker": "btc_usd"})
    
    assert response.status_code == 200
    data = response.json()
    assert data["ticker"] == "btc_usd"
    assert data["price"] == 51000.0
    assert data["timestamp"] == 1609545600
    mock_price_service.get_latest_price.assert_called_once_with("btc_usd")


def test_get_latest_not_found(client: TestClient, mock_price_service: MagicMock):
    """Проверка 404 при отсутствии данных."""
    mock_price_service.get_latest_price = AsyncMock(return_value=None)
    
    response = client.get("/api/v1/prices/latest", params={"ticker": "unknown"})
    
    assert response.status_code == 404
    assert "Нет данных" in response.json()["detail"]


def test_get_by_date_success(client: TestClient, mock_price_service: MagicMock, sample_price_ticks):
    """Проверка успешного получения цен по дате."""
    from_date = date(2021, 1, 1)
    to_date = date(2021, 1, 2)
    mock_price_service.get_prices_by_date_range = AsyncMock(return_value=[sample_price_ticks[0]])
    
    response = client.get(
        "/api/v1/prices/by-date",
        params={"ticker": "btc_usd", "from_date": "2021-01-01", "to_date": "2021-01-02"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    mock_price_service.get_prices_by_date_range.assert_called_once_with("btc_usd", from_date, to_date)


def test_get_by_date_without_to_date(client: TestClient, mock_price_service: MagicMock, sample_price_ticks):
    """Проверка получения цен по одной дате (to_date=None)."""
    from_date = date(2021, 1, 1)
    mock_price_service.get_prices_by_date_range = AsyncMock(return_value=[sample_price_ticks[0]])
    
    response = client.get(
        "/api/v1/prices/by-date",
        params={"ticker": "btc_usd", "from_date": "2021-01-01"}
    )
    
    assert response.status_code == 200
    mock_price_service.get_prices_by_date_range.assert_called_once_with("btc_usd", from_date, None)


def test_get_by_date_missing_params(client: TestClient):
    """Проверка 422 при отсутствии обязательных параметров."""
    response = client.get("/api/v1/prices/by-date", params={"ticker": "btc_usd"})
    assert response.status_code == 422
    
    response = client.get("/api/v1/prices/by-date", params={"from_date": "2021-01-01"})
    assert response.status_code == 422
