"""Тесты для app.infrastructure.celery.poller."""
from unittest.mock import AsyncMock, MagicMock, patch, call
import time

import pytest

from app.infrastructure.celery.poller import run_fetch_and_save, TICKERS
from app.infrastructure.db.postgres.schemas import PriceTick


@patch("app.infrastructure.celery.poller.DatabaseHelper")
@patch("app.infrastructure.celery.poller.DeribitClient")
def test_run_fetch_and_save_success(mock_client_class, mock_db_helper_class):
    """Проверка успешного выполнения run_fetch_and_save."""
    # Настройка моков
    mock_client = MagicMock()
    mock_client.get_index_price = AsyncMock(side_effect=[50000.0, 3000.0])  # btc_usd, eth_usd
    mock_client_class.return_value = mock_client
    
    mock_session = MagicMock()
    mock_transaction_context = MagicMock()
    mock_transaction_context.__enter__ = MagicMock(return_value=mock_session)
    mock_transaction_context.__exit__ = MagicMock(return_value=None)
    
    mock_db_helper = MagicMock()
    mock_db_helper.transaction.return_value = mock_transaction_context
    mock_db_helper_class.return_value = mock_db_helper
    
    deribit_url = "https://www.deribit.com/api/v2"
    database_url = "postgresql://user:pass@localhost:5432/db"
    
    # Выполнение
    run_fetch_and_save(deribit_url, database_url)
    
    # Проверки
    mock_client_class.assert_called_once_with(deribit_url)
    mock_db_helper_class.assert_called_once_with(database_url)
    mock_db_helper.connect.assert_called_once()
    mock_db_helper.close.assert_called_once()
    
    # Проверяем, что get_index_price вызван для каждого тикера (async)
    assert mock_client.get_index_price.await_count == 2
    await_calls = mock_client.get_index_price.await_args_list
    assert any(call[0][0] == "btc_usd" for call in await_calls)
    assert any(call[0][0] == "eth_usd" for call in await_calls)
    
    # Проверяем, что session.add вызван 2 раза
    assert mock_session.add.call_count == 2
    
    # Проверяем аргументы session.add
    add_calls = mock_session.add.call_args_list
    assert len(add_calls) == 2
    
    # Проверяем первый вызов (btc_usd)
    first_tick = add_calls[0][0][0]
    assert isinstance(first_tick, PriceTick)
    assert first_tick.ticker == "btc_usd"
    assert first_tick.price == 50000.0
    assert isinstance(first_tick.timestamp, int)
    
    # Проверяем второй вызов (eth_usd)
    second_tick = add_calls[1][0][0]
    assert isinstance(second_tick, PriceTick)
    assert second_tick.ticker == "eth_usd"
    assert second_tick.price == 3000.0
    assert isinstance(second_tick.timestamp, int)
    
    # Проверяем, что timestamp одинаковый для обеих записей
    assert first_tick.timestamp == second_tick.timestamp


@patch("app.infrastructure.celery.poller.DatabaseHelper")
@patch("app.infrastructure.celery.poller.DeribitClient")
def test_run_fetch_and_save_tickers_order(mock_client_class, mock_db_helper_class):
    """Проверка порядка обработки тикеров."""
    mock_client = MagicMock()
    mock_client.get_index_price = AsyncMock(return_value=100.0)
    mock_client_class.return_value = mock_client
    
    mock_session = MagicMock()
    mock_transaction_context = MagicMock()
    mock_transaction_context.__enter__ = MagicMock(return_value=mock_session)
    mock_transaction_context.__exit__ = MagicMock(return_value=None)
    
    mock_db_helper = MagicMock()
    mock_db_helper.transaction.return_value = mock_transaction_context
    mock_db_helper_class.return_value = mock_db_helper
    
    run_fetch_and_save("http://test", "postgresql://test")
    
    # Проверяем порядок вызовов (async)
    calls = mock_client.get_index_price.await_args_list
    assert calls[0][0][0] == TICKERS[0]  # btc_usd
    assert calls[1][0][0] == TICKERS[1]  # eth_usd


@patch("app.infrastructure.celery.poller.DatabaseHelper")
@patch("app.infrastructure.celery.poller.DeribitClient")
def test_run_fetch_and_save_timestamp(mock_client_class, mock_db_helper_class):
    """Проверка использования текущего timestamp."""
    mock_client = MagicMock()
    mock_client.get_index_price = AsyncMock(return_value=100.0)
    mock_client_class.return_value = mock_client
    
    mock_session = MagicMock()
    mock_transaction_context = MagicMock()
    mock_transaction_context.__enter__ = MagicMock(return_value=mock_session)
    mock_transaction_context.__exit__ = MagicMock(return_value=None)
    
    mock_db_helper = MagicMock()
    mock_db_helper.transaction.return_value = mock_transaction_context
    mock_db_helper_class.return_value = mock_db_helper
    
    before_time = int(time.time())
    run_fetch_and_save("http://test", "postgresql://test")
    after_time = int(time.time())
    
    # Проверяем, что timestamp в разумных пределах
    add_calls = mock_session.add.call_args_list
    for call_args in add_calls:
        tick = call_args[0][0]
        assert before_time <= tick.timestamp <= after_time
