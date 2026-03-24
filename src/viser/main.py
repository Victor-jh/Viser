"""Viser application factory and lifespan management."""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI

from viser.config import settings
from viser.context.engine import ContextEngine
from viser.events import InMemoryEventBus


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Start and stop core services."""
    event_bus = InMemoryEventBus()
    context_engine = ContextEngine(event_bus)

    app.state.event_bus = event_bus
    app.state.context_engine = context_engine

    await context_engine.start()
    yield
    await context_engine.stop()


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        description="Proactive Human Support System",
        version="0.1.0",
        lifespan=lifespan,
    )

    from viser.api.v1.router import v1_router
    app.include_router(v1_router, prefix="/api/v1")

    return app


app = create_app()
