"""Модуль для объединения всех роутов."""
from fastapi import APIRouter

from app.config import get_settings
from app.presentation.api.prices import router as prices_router

settings = get_settings()

router = APIRouter()


@router.get("/")
async def root():
    return {"message": settings.project_name, "version": "0.1.0", "docs": "/docs"}


router.include_router(prices_router, prefix=settings.api_v1_prefix)

