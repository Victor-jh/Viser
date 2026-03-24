"""V1 API router aggregation."""

from fastapi import APIRouter

from .signals import router as signals_router

v1_router = APIRouter()
v1_router.include_router(signals_router, prefix="/signals", tags=["signals"])
