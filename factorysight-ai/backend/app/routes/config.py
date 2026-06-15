from __future__ import annotations

from fastapi import APIRouter

from app.database import get_tolerances, update_tolerances
from app.models import ToleranceConfig


router = APIRouter(prefix="/config", tags=["config"])


@router.get("/tolerances", response_model=ToleranceConfig)
def read_tolerances() -> ToleranceConfig:
    return get_tolerances()


@router.post("/tolerances", response_model=ToleranceConfig)
def write_tolerances(config: ToleranceConfig) -> ToleranceConfig:
    return update_tolerances(config)
