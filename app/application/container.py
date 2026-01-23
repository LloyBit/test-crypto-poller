"""Контейнер для сервисов с зависимостями, синглтонами. Ленивая инициализация. property getter для сервисов"""
from app.infrastructure.container import InfrastructureContainer
from app.config import Settings
from app.application.services.price_service import PriceService


class ServicesContainer:
    """Контейнер для бизнес-логики сервисов."""
    
    def __init__(self, settings: Settings, infra: InfrastructureContainer):
        self._settings = settings
        self._infra = infra
        self._price_service: PriceService | None = None
    
    @property
    def price_service(self) -> PriceService:
        """Получить price service."""
        if self._price_service is None:
            self._price_service = PriceService(
                price_repository=self._infra.price_tick_repo
            )
        return self._price_service