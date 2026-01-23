"""Контейнер инфраструктурных компонентов."""

from app.infrastructure.db.postgres.database import DatabaseHelper
from app.infrastructure.db.postgres.price_repository import PriceTickRepository
from app.config import Settings


class InfrastructureContainer:
    """Контейнер для инфраструктурных компонентов."""

    def __init__(self, settings: Settings):
        self._settings = settings
        self._db_helper: DatabaseHelper | None = None
        self._price_tick_repo: PriceTickRepository | None = None

    @property
    def db_helper(self) -> DatabaseHelper:
        """Получить database helper."""
        if self._db_helper is None:
            self._db_helper = DatabaseHelper(self._settings.database_url)
        return self._db_helper

    @property
    def price_tick_repo(self) -> PriceTickRepository:
        """Репозиторий price_ticks для FastAPI."""
        if self._price_tick_repo is None:
            self._price_tick_repo = PriceTickRepository(self.db_helper)
        return self._price_tick_repo