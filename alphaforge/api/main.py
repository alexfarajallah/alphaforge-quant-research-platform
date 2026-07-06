"""FastAPI application factory."""

from time import monotonic

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from alphaforge.api.routes_backtest import router as backtest_router
from alphaforge.api.routes_data import router as data_router
from alphaforge.api.routes_factors import router as factors_router
from alphaforge.api.routes_health import router as health_router
from alphaforge.api.routes_research import router as research_router
from alphaforge.config.settings import get_settings
from alphaforge.db.database import create_db_engine, init_db
from alphaforge.utils.errors import AlphaForgeError
from alphaforge.utils.logging import configure_logging


def create_app() -> FastAPI:
    """Create and configure the FastAPI app."""

    settings = get_settings()
    configure_logging(settings.log_level)
    init_db(create_db_engine(settings.database_url))
    app = FastAPI(
        title="AlphaForge",
        version="0.1.0",
        description="Quant research and transaction-cost-aware backtesting platform.",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "http://localhost:8080",
            "http://127.0.0.1:8080",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.state.started_at = monotonic()
    app.include_router(health_router)
    app.include_router(factors_router)
    app.include_router(data_router)
    app.include_router(research_router)
    app.include_router(backtest_router)

    @app.exception_handler(AlphaForgeError)
    async def alphaforge_error_handler(_request: Request, exc: AlphaForgeError) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content={"error": type(exc).__name__, "detail": str(exc)},
        )

    @app.exception_handler(ValidationError)
    async def validation_error_handler(_request: Request, exc: ValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={"error": "ValidationError", "detail": exc.errors()},
        )

    return app


app = create_app()
