"""Репозиторий для чтения price_ticks (sync)."""
from datetime import date, datetime, time

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.infrastructure.db.postgres.database import DatabaseHelper
from app.infrastructure.db.postgres.schemas import PriceTick


class PriceTickRepository:
    """get_all, get_latest, get_by_date_range по ticker."""

    def __init__(self, db_helper: DatabaseHelper):
        self._db = db_helper

    def get_all(self, ticker: str) -> list[PriceTick]:
        """Все записи по ticker, по возрастанию timestamp."""
        with self._db.session_only() as s:
            r = s.execute(
                select(PriceTick).where(PriceTick.ticker == ticker).order_by(PriceTick.timestamp)
            )
            return list(r.scalars().all())

    def get_latest(self, ticker: str) -> PriceTick | None:
        """Последняя запись по ticker (макс. timestamp)."""
        with self._db.session_only() as s:
            r = s.execute(
                select(PriceTick)
                .where(PriceTick.ticker == ticker)
                .order_by(PriceTick.timestamp.desc())
                .limit(1)
            )
            return r.scalar_one_or_none()

    def get_by_date_range(
        self, ticker: str, from_date: date, to_date: date | None
    ) -> list[PriceTick]:
        """Записи по ticker за [from_date 00:00, to_date 23:59:59]. Если to_date нет — to_date=from_date."""
        to = to_date or from_date
        from_ts = int(datetime.combine(from_date, time.min).timestamp())
        to_ts = int(datetime.combine(to, time.max).timestamp())
        with self._db.session_only() as s:
            r = s.execute(
                select(PriceTick)
                .where(PriceTick.ticker == ticker, PriceTick.timestamp >= from_ts, PriceTick.timestamp <= to_ts)
                .order_by(PriceTick.timestamp)
            )
            return list(r.scalars().all())
