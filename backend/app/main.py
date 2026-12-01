"""Application assembly only; endpoints live under api/routes."""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from .repositories.records import build_repository
from .storage.assets import build_storage
from .core.http import register_http_handlers
from .api.routes import catalog, sessions, assets, personalizations, studio, admin, orders, payments, accounts

logging.basicConfig(level=logging.INFO, format="%(message)s")


@asynccontextmanager
async def lifespan(app):
    app.state.repo, app.state.storage = build_repository(), build_storage()
    yield

app = FastAPI(title="Booktimes", lifespan=lifespan)
register_http_handlers(app)
for routes in (catalog, sessions, assets, personalizations, studio, admin, orders, payments, accounts):
    app.include_router(routes.router)
