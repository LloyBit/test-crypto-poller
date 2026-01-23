"""Тесты для app.dependencies."""
from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException

from app.dependencies import get_services, get_infrastructure, get_price_tick_repo
from app.application.container import ServicesContainer
from app.infrastructure.container import InfrastructureContainer
from app.infrastructure.db.postgres.price_repository import PriceTickRepository


def test_get_services_success():
    """Проверка получения ServicesContainer при наличии в app.state."""
    mock_request = MagicMock()
    mock_service_container = MagicMock(spec=ServicesContainer)
    mock_request.app.state.service_container = mock_service_container
    
    result = get_services(mock_request)
    assert result is mock_service_container


def test_get_services_missing():
    """Проверка HTTPException 500 при отсутствии service_container."""
    mock_request = MagicMock()
    del mock_request.app.state.service_container
    
    with pytest.raises(HTTPException) as exc_info:
        get_services(mock_request)
    
    assert exc_info.value.status_code == 500
    assert "ServicesContainer" in exc_info.value.detail


def test_get_infrastructure_success():
    """Проверка получения InfrastructureContainer при наличии в app.state."""
    mock_request = MagicMock()
    mock_infra = MagicMock(spec=InfrastructureContainer)
    mock_request.app.state.infra = mock_infra
    
    result = get_infrastructure(mock_request)
    assert result is mock_infra


def test_get_infrastructure_missing():
    """Проверка HTTPException 500 при отсутствии infra."""
    mock_request = MagicMock()
    del mock_request.app.state.infra
    
    with pytest.raises(HTTPException) as exc_info:
        get_infrastructure(mock_request)
    
    assert exc_info.value.status_code == 500
    assert "InfrastructureContainer" in exc_info.value.detail


def test_get_price_tick_repo_success():
    """Проверка получения PriceTickRepository через infra."""
    mock_request = MagicMock()
    mock_repo = MagicMock(spec=PriceTickRepository)
    mock_infra = MagicMock(spec=InfrastructureContainer)
    mock_infra.price_tick_repo = mock_repo
    mock_request.app.state.infra = mock_infra
    
    result = get_price_tick_repo(mock_request)
    assert result is mock_repo
