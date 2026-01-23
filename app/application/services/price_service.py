"""Сервис для работы с ценами криптовалют."""
from datetime import date

from app.infrastructure.db.postgres.price_repository import PriceTickRepository
from app.infrastructure.db.postgres.schemas import PriceTick


class PriceService:
    """Сервис для получения цен криптовалют."""

    def __init__(self, price_repository: PriceTickRepository):
        """Инициализация сервиса с репозиторием."""
        self._repository = price_repository

    def get_all_prices(self, ticker: str) -> list[PriceTick]:
        """Получить все сохранённые цены по тикеру."""
        return self._repository.get_all(ticker)

    def get_latest_price(self, ticker: str) -> PriceTick | None:
        """Получить последнюю цену по тикеру."""
        return self._repository.get_latest(ticker)

    def get_prices_by_date_range(
        self, ticker: str, from_date: date, to_date: date | None
    ) -> list[PriceTick]:
        """Получить цены за период [from_date, to_date]."""
        return self._repository.get_by_date_range(ticker, from_date, to_date)
