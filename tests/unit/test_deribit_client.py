"""Тесты для app.infrastructure.deribit.client."""
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import aiohttp

from app.infrastructure.deribit.client import DeribitClient


@pytest.mark.asyncio
async def test_get_index_price_success():
    """Проверка успешного получения index_price."""
    client = DeribitClient("https://www.deribit.com/api/v2")
    
    mock_response = MagicMock()
    mock_response.json = AsyncMock(return_value={
        "jsonrpc": "2.0",
        "result": {"index_price": 50000.5},
        "id": 1
    })
    mock_response.raise_for_status = MagicMock()
    mock_response.__aenter__ = AsyncMock(return_value=mock_response)
    mock_response.__aexit__ = AsyncMock(return_value=None)
    
    mock_session = MagicMock()
    mock_session.post = MagicMock(return_value=mock_response)
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=None)
    
    with patch("aiohttp.ClientSession") as mock_session_class:
        mock_session_class.return_value = mock_session
        
        price = await client.get_index_price("btc_usd")
    
    assert price == 50000.5
    assert isinstance(price, float)
    mock_session.post.assert_called_once()
    mock_response.raise_for_status.assert_called_once()


@pytest.mark.asyncio
async def test_get_index_price_with_trailing_slash():
    """Проверка обработки base_url с trailing slash."""
    client = DeribitClient("https://www.deribit.com/api/v2/")
    
    mock_response = MagicMock()
    mock_response.json = AsyncMock(return_value={
        "jsonrpc": "2.0",
        "result": {"index_price": 3000.0},
        "id": 1
    })
    mock_response.raise_for_status = MagicMock()
    mock_response.__aenter__ = AsyncMock(return_value=mock_response)
    mock_response.__aexit__ = AsyncMock(return_value=None)
    
    mock_session = MagicMock()
    mock_session.post = MagicMock(return_value=mock_response)
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=None)
    
    with patch("aiohttp.ClientSession") as mock_session_class:
        mock_session_class.return_value = mock_session
        
        price = await client.get_index_price("eth_usd")
    
    assert price == 3000.0
    # Проверяем, что URL без trailing slash
    call_args = mock_session.post.call_args
    assert call_args[0][0] == "https://www.deribit.com/api/v2"


@pytest.mark.asyncio
async def test_get_index_price_api_error():
    """Проверка обработки ошибки от API."""
    client = DeribitClient("https://www.deribit.com/api/v2")
    
    mock_response = MagicMock()
    mock_response.json = AsyncMock(return_value={
        "jsonrpc": "2.0",
        "error": {"code": -32602, "message": "Invalid params"},
        "id": 1
    })
    mock_response.raise_for_status = MagicMock()
    mock_response.__aenter__ = AsyncMock(return_value=mock_response)
    mock_response.__aexit__ = AsyncMock(return_value=None)
    
    mock_session = MagicMock()
    mock_session.post = MagicMock(return_value=mock_response)
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=None)
    
    with patch("aiohttp.ClientSession") as mock_session_class:
        mock_session_class.return_value = mock_session
        
        with pytest.raises(RuntimeError) as exc_info:
            await client.get_index_price("invalid")
    
    assert "Deribit API error" in str(exc_info.value)


@pytest.mark.asyncio
async def test_get_index_price_http_error():
    """Проверка обработки HTTP ошибки (raise_for_status)."""
    client = DeribitClient("https://www.deribit.com/api/v2")
    
    mock_response = MagicMock()
    mock_response.raise_for_status.side_effect = aiohttp.ClientResponseError(
        request_info=MagicMock(),
        history=(),
        status=500,
        message="Server error"
    )
    mock_response.__aenter__ = AsyncMock(return_value=mock_response)
    mock_response.__aexit__ = AsyncMock(return_value=None)
    
    mock_session = MagicMock()
    mock_session.post = MagicMock(return_value=mock_response)
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=None)
    
    with patch("aiohttp.ClientSession") as mock_session_class:
        mock_session_class.return_value = mock_session
        
        with pytest.raises(aiohttp.ClientResponseError):
            await client.get_index_price("btc_usd")
