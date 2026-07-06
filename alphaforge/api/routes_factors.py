"""Factor discovery routes."""

from fastapi import APIRouter

from alphaforge.factors.registry import default_registry

router = APIRouter(tags=["factors"])


@router.get("/factors")
def list_factors() -> dict[str, object]:
    """List registered factors and descriptions."""

    registry = default_registry()
    return {"factors": registry.describe()}
