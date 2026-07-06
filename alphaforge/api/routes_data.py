"""Data routes."""

from fastapi import APIRouter

from alphaforge.data.loaders import load_sample_data

router = APIRouter(prefix="/data", tags=["data"])


@router.get("/sample")
def sample_data_summary() -> dict[str, object]:
    """Return metadata for the built-in synthetic sample dataset."""

    frame = load_sample_data()
    return {
        "rows": len(frame),
        "symbols": sorted(frame["symbol"].unique().tolist()),
        "start_date": str(frame["date"].min()),
        "end_date": str(frame["date"].max()),
    }
