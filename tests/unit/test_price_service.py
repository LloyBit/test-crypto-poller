"""Тесты для app.application.services.price_service."""
from datetime import date
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.application.services.price_service import PriceService
from app.infrastructure.db.postgres.price_repository import PriceTickRepository
from app.infrastructure.db.postgres.schemas import PriceTick


@pytest.fixture
def mock_repository():
    """Мок PriceTickRepository."""
    repo = MagicMock(spec=PriceTickRepository)
    return repo


@pytest.fixture
def price_service(mock_repository):
    """Экземпляр PriceService с моком репозитория."""
    return PriceService(price_repository=mock_repository)


@pytest.mark.asyncio
async def test_get_all_prices(price_service: PriceService, mock_repository: MagicMock):
    """Проверка получения всех цен по тикеру."""
    sample_ticks = [
        PriceTick(id=1, ticker="btc_usd", price=50000.0, timestamp=1609459200),
        PriceTick(id=2, ticker="btc_usd", price=51000.0, timestamp=1609545600),
    ]
    mock_repository.get_all = AsyncMock(return_value=sample_ticks)
    
    result = await price_service.get_all_prices("btc_usd")
    
    assert len(result) == 2
    assert result[0].ticker == "btc_usd"
    assert result[0].price == 50000.0
    mock_repository.get_all.assert_called_once_with("btc_usd")


@pytest.mark.asyncio
async def test_get_latest_price_found(price_service: PriceService, mock_repository: MagicMock):
    """Проверка получения последней цены - найдена."""
    sample_tick = PriceTick(id=2, ticker="btc_usd", price=51000.0, timestamp=1609545600)
    mock_repository.get_latest = AsyncMock(return_value=sample_tick)
    
    result = await price_service.get_latest_price("btc_usd")
    
    assert result is not None
    assert result.ticker == "btc_usd"
    assert result.price == 51000.0
    mock_repository.get_latest.assert_called_once_with("btc_usd")


@pytest.mark.asyncio
async def test_get_latest_price_not_found(price_service: PriceService, mock_repository: MagicMock):
    """Проверка получения последней цены - не найдена."""
    mock_repository.get_latest = AsyncMock(return_value=None)
    
    result = await price_service.get_latest_price("unknown")
    
    assert result is None
    mock_repository.get_latest.assert_called_once_with("unknown")


@pytest.mark.asyncio
async def test_get_prices_by_date_range_with_to_date(
    price_service: PriceService, mock_repository: MagicMock
):
    """Проверка получения цен по диапазону дат с указанным to_date."""
    from_date = date(2021, 1, 1)
    to_date = date(2021, 1, 2)
    sample_ticks = [PriceTick(id=1, ticker="btc_usd", price=50000.0, timestamp=1609459200)]
    mock_repository.get_by_date_range = AsyncMock(return_value=sample_ticks)
    
    result = await price_service.get_prices_by_date_range("btc_usd", from_date, to_date)
    
    assert len(result) == 1
    assert result[0].ticker == "btc_usd"
    mock_repository.get_by_date_range.assert_called_once_with("btc_usd", from_date, to_date)


@pytest.mark.asyncio
async def test_get_prices_by_date_range_without_to_date(
    price_service: PriceService, mock_repository: MagicMock
):
    """Проверка получения цен по диапазону дат без to_date."""
    from_date = date(2021, 1, 1)
    sample_ticks = [PriceTick(id=1, ticker="btc_usd", price=50000.0, timestamp=1609459200)]
    mock_repository.get_by_date_range = AsyncMock(return_value=sample_ticks)
    
    result = await price_service.get_prices_by_date_range("btc_usd", from_date, None)
    
    assert len(result) == 1
    mock_repository.get_by_date_range.assert_called_once_with("btc_usd", from_date, None)
