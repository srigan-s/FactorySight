from __future__ import annotations

from fastapi import APIRouter

from app.database import get_kpis
from app.models import KPIResponse


router = APIRouter(tags=["kpis"])


@router.get("/kpis", response_model=KPIResponse)
def read_kpis() -> dict[str, object]:
    return get_kpis()
