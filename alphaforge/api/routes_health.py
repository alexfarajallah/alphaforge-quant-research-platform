"""Health, readiness, and platform metrics routes."""

from time import monotonic

from fastapi import APIRouter, Request

from alphaforge.db.database import check_database_connection
from alphaforge.factors.registry import default_registry

router = APIRouter(tags=["platform"])


@router.get("/health")
def health() -> dict[str, str]:
    """Liveness check."""

    return {"status": "ok"}


@router.get("/ready")
def ready() -> dict[str, object]:
    """Readiness check including database connectivity."""

    connected = check_database_connection()
    return {"status": "ready" if connected else "not_ready", "database_connected": connected}


@router.get("/metrics")
def platform_metrics(request: Request) -> dict[str, object]:
    """Return lightweight platform-level operational metrics."""

    started_at = getattr(request.app.state, "started_at", monotonic())
    endpoints = sorted(
        {route.path for route in request.app.routes if getattr(route, "include_in_schema", False)}
    )
    return {
        "uptime_seconds": round(monotonic() - started_at, 6),
        "registered_factors": default_registry().list_names(),
        "available_endpoints": endpoints,
        "database_connected": check_database_connection(),
    }
