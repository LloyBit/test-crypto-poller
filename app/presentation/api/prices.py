"""GET /api/v1/prices: все, последняя, по дате. Обязательный query ticker."""
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query

from app.dependencies import get_price_service
from app.application.services.price_service import PriceService
from app.presentation.schemas import PriceTickResponse

router = APIRouter(prefix="/prices", tags=["prices"])


def _to(r) -> PriceTickResponse:
    return PriceTickResponse(ticker=r.ticker, price=r.price, timestamp=r.timestamp)


@router.get("/", response_model=list[PriceTickResponse])
def get_all(
    ticker: str = Query(..., min_length=1),
    service: PriceService = Depends(get_price_service),
):
    """Все сохранённые данные по валюте (ticker)."""
    rows = service.get_all_prices(ticker)
    return [_to(r) for r in rows]


@router.get("/latest", response_model=PriceTickResponse)
def get_latest(
    ticker: str = Query(..., min_length=1),
    service: PriceService = Depends(get_price_service),
):
    """Последняя цена валюты. 404 если нет данных."""
    row = service.get_latest_price(ticker)
    if row is None:
        raise HTTPException(status_code=404, detail="Нет данных по указанному ticker")
    return _to(row)


@router.get("/by-date", response_model=list[PriceTickResponse])
def get_by_date(
    ticker: str = Query(..., min_length=1),
    from_date: date = Query(..., description="YYYY-MM-DD"),
    to_date: date | None = Query(None, description="YYYY-MM-DD, необязательно"),
    service: PriceService = Depends(get_price_service),
):
    """Цены за период [from_date, to_date]. Если to_date нет — один день from_date."""
    rows = service.get_prices_by_date_range(ticker, from_date, to_date)
    return [_to(r) for r in rows]
