"""Celery app и задача fetch_and_save_prices (Beat каждую минуту)."""
from celery import Celery

from app.config import get_settings
from app.infrastructure.celery.poller import run_fetch_and_save

settings = get_settings()

app = Celery("crypto_poller")
app.conf.broker_url = settings.redis_url
app.conf.result_backend = settings.redis_url

app.conf.beat_schedule = {
    "fetch-prices-every-minute": {
        "task": "app.infrastructure.celery.celery_app.fetch_and_save_prices",
        "schedule": 60.0,
    },
}
app.conf.timezone = "UTC"


@app.task(name="app.infrastructure.celery.celery_app.fetch_and_save_prices")
def fetch_and_save_prices() -> None:
    """Вызывает run_fetch_and_save с актуальными настройками."""
    s = get_settings()
    run_fetch_and_save(s.deribit_api_url, s.database_url)
