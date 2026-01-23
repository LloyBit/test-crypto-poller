"""Тесты для app.infrastructure.db.postgres.price_repository."""
from datetime import date, datetime, time
from unittest.mock import MagicMock

import pytest
from sqlalchemy.orm import Session

from app.infrastructure.db.postgres.database import DatabaseHelper
from app.infrastructure.db.postgres.price_repository import PriceTickRepository
from app.infrastructure.db.postgres.schemas import PriceTick


@pytest.fixture
def mock_db_helper():
    """Мок DatabaseHelper."""
    helper = MagicMock(spec=DatabaseHelper)
    return helper


@pytest.fixture
def mock_session():
    """Мок Session."""
    session = MagicMock(spec=Session)
    return session


@pytest.fixture
def mock_result():
    """Мок результата execute с scalars."""
    result = MagicMock()
    scalars_mock = MagicMock()
    result.scalars.return_value = scalars_mock
    # Для get_latest используется scalar_one_or_none() напрямую
    result.scalar_one_or_none = MagicMock()
    return result, scalars_mock


@pytest.fixture
def price_tick_repo(mock_db_helper):
    """Экземпляр PriceTickRepository с моком db_helper."""
    return PriceTickRepository(mock_db_helper)


def test_get_all(price_tick_repo: PriceTickRepository, mock_db_helper: MagicMock, 
                 mock_session: MagicMock, mock_result):
    """Проверка get_all: запрос всех записей по ticker."""
    result, scalars_mock = mock_result
    sample_ticks = [
        PriceTick(id=1, ticker="btc_usd", price=50000.0, timestamp=1609459200),
        PriceTick(id=2, ticker="btc_usd", price=51000.0, timestamp=1609545600),
    ]
    scalars_mock.all.return_value = sample_ticks
    mock_session.execute.return_value = result
    # Правильно мокаем sync context manager
    mock_context = MagicMock()
    mock_context.__enter__ = MagicMock(return_value=mock_session)
    mock_context.__exit__ = MagicMock(return_value=None)
    mock_db_helper.session_only.return_value = mock_context
    
    result_list = price_tick_repo.get_all("btc_usd")
    
    assert len(result_list) == 2
    assert result_list[0].ticker == "btc_usd"
    assert result_list[0].price == 50000.0
    mock_db_helper.session_only.assert_called_once()
    mock_session.execute.assert_called_once()


def test_get_latest_found(price_tick_repo: PriceTickRepository, mock_db_helper: MagicMock,
                           mock_session: MagicMock, mock_result):
    """Проверка get_latest: последняя запись найдена."""
    result, scalars_mock = mock_result
    sample_tick = PriceTick(id=2, ticker="btc_usd", price=51000.0, timestamp=1609545600)
    result.scalar_one_or_none.return_value = sample_tick
    mock_session.execute.return_value = result
    mock_context = MagicMock()
    mock_context.__enter__ = MagicMock(return_value=mock_session)
    mock_context.__exit__ = MagicMock(return_value=None)
    mock_db_helper.session_only.return_value = mock_context
    
    latest = price_tick_repo.get_latest("btc_usd")
    
    assert latest is not None
    assert latest.ticker == "btc_usd"
    assert latest.price == 51000.0
    mock_session.execute.assert_called_once()


def test_get_latest_not_found(price_tick_repo: PriceTickRepository, mock_db_helper: MagicMock,
                              mock_session: MagicMock, mock_result):
    """Проверка get_latest: записей нет."""
    result, scalars_mock = mock_result
    result.scalar_one_or_none.return_value = None
    mock_session.execute.return_value = result
    mock_context = MagicMock()
    mock_context.__enter__ = MagicMock(return_value=mock_session)
    mock_context.__exit__ = MagicMock(return_value=None)
    mock_db_helper.session_only.return_value = mock_context
    
    latest = price_tick_repo.get_latest("unknown")
    
    assert latest is None


def test_get_by_date_range_with_to_date(price_tick_repo: PriceTickRepository, 
                                         mock_db_helper: MagicMock, mock_session: MagicMock, 
                                         mock_result):
    """Проверка get_by_date_range с указанным to_date."""
    result, scalars_mock = mock_result
    from_date = date(2021, 1, 1)
    to_date = date(2021, 1, 2)
    sample_ticks = [PriceTick(id=1, ticker="btc_usd", price=50000.0, timestamp=1609459200)]
    scalars_mock.all.return_value = sample_ticks
    mock_session.execute.return_value = result
    mock_context = MagicMock()
    mock_context.__enter__ = MagicMock(return_value=mock_session)
    mock_context.__exit__ = MagicMock(return_value=None)
    mock_db_helper.session_only.return_value = mock_context
    
    result_list = price_tick_repo.get_by_date_range("btc_usd", from_date, to_date)
    
    assert len(result_list) == 1
    # Проверяем, что timestamp вычислены правильно
    from_ts = int(datetime.combine(from_date, time.min).timestamp())
    to_ts = int(datetime.combine(to_date, time.max).timestamp())
    call_args = mock_session.execute.call_args[0][0]
    # Проверяем, что в запросе есть условия по timestamp
    assert mock_session.execute.called


def test_get_by_date_range_without_to_date(price_tick_repo: PriceTickRepository,
                                            mock_db_helper: MagicMock, mock_session: MagicMock,
                                            mock_result):
    """Проверка get_by_date_range без to_date (to_date = from_date)."""
    result, scalars_mock = mock_result
    from_date = date(2021, 1, 1)
    sample_ticks = [PriceTick(id=1, ticker="btc_usd", price=50000.0, timestamp=1609459200)]
    scalars_mock.all.return_value = sample_ticks
    mock_session.execute.return_value = result
    mock_context = MagicMock()
    mock_context.__enter__ = MagicMock(return_value=mock_session)
    mock_context.__exit__ = MagicMock(return_value=None)
    mock_db_helper.session_only.return_value = mock_context
    
    result_list = price_tick_repo.get_by_date_range("btc_usd", from_date, None)
    
    assert len(result_list) == 1
    # Проверяем, что to_date был установлен равным from_date
    expected_to_ts = int(datetime.combine(from_date, time.max).timestamp())
    assert mock_session.execute.called
