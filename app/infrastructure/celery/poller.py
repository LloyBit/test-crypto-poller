"""Периодический опрос Deribit: index price btc_usd, eth_usd и сохранение в Postgres."""
import asyncio
import time

from app.infrastructure.deribit.client import DeribitClient
from app.infrastructure.db.postgres.database import DatabaseHelper
from app.infrastructure.db.postgres.schemas import PriceTick

TICKERS = ("btc_usd", "eth_usd")


async def _fetch_prices(client: DeribitClient) -> dict[str, float]:
    """Асинхронно получает цены для всех тикеров."""
    prices = {}
    for index_name in TICKERS:
        prices[index_name] = await client.get_index_price(index_name)
    return prices


def run_fetch_and_save(deribit_url: str, database_url: str) -> None:
    """Для каждого btc_usd, eth_usd: запрос index_price в Deribit, INSERT в price_ticks."""
    client = DeribitClient(deribit_url)
    ts = int(time.time())
    prices = asyncio.run(_fetch_prices(client))
    db_helper = DatabaseHelper(database_url)
    db_helper.connect()
    with db_helper.transaction() as session:
        for index_name in TICKERS:
            session.add(PriceTick(ticker=index_name, price=prices[index_name], timestamp=ts))
    db_helper.close()
