"""Dependencies для FastAPI."""
from fastapi import Request, HTTPException

from app.application.container import ServicesContainer
from app.application.services.price_service import PriceService
from app.config import Settings
from app.infrastructure.container import InfrastructureContainer
from app.infrastructure.db.postgres.price_repository import PriceTickRepository


def get_services(request: Request) -> ServicesContainer:
    """Получить контейнер сервисов из app.state."""
    if not hasattr(request.app.state, 'service_container'):
        raise HTTPException(
            status_code=500,
            detail="ServicesContainer упал. Проверьте lifespan."
        )
    return request.app.state.service_container


def get_infrastructure(request: Request) -> InfrastructureContainer:
    """Получить контейнер инфраструктуры из app.state."""
    if not hasattr(request.app.state, 'infra'):
        raise HTTPException(
            status_code=500,
            detail="InfrastructureContainer упал. Проверьте lifespan."
        )
    return request.app.state.infra


def get_price_service(request: Request) -> PriceService:
    """Получить price service из контейнера сервисов."""
    return get_services(request).price_service


def get_price_tick_repo(request: Request) -> PriceTickRepository:
    """Репозиторий price_ticks из infra."""
    return get_infrastructure(request).price_tick_repo

