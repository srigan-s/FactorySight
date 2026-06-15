from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Optional

import cv2
import numpy as np
from fastapi import APIRouter, File, HTTPException, Query, UploadFile

from app.database import DATA_DIR, get_inspection, get_tolerances, insert_inspection, list_inspections
from app.models import InspectionResult
from app.vision.classifier import classify_frame
from app.vision.utils import frame_to_data_url


router = APIRouter(tags=["inspections"])


@router.post("/inspect/image")
async def inspect_image(file: UploadFile = File(...)) -> dict[str, object]:
    payload = await file.read()
    np_buffer = np.frombuffer(payload, np.uint8)
    frame = cv2.imdecode(np_buffer, cv2.IMREAD_COLOR)
    if frame is None:
        raise HTTPException(status_code=400, detail="Uploaded file is not a readable image")

    analysis = classify_frame(frame, get_tolerances())
    snapshot_path = _save_snapshot(analysis.annotated_frame, source_name=file.filename or "upload")
    stored = insert_inspection(analysis.to_create(snapshot_path=snapshot_path))
    return {"inspection": stored, "frame": frame_to_data_url(analysis.annotated_frame)}


@router.get("/inspections", response_model=list[InspectionResult])
def read_inspections(
    status: Optional[str] = Query(default=None, pattern="^(PASS|FAIL|REVIEW|pass|fail|review)$"),
    limit: int = Query(default=200, ge=1, le=1000),
) -> list[dict[str, object]]:
    return list_inspections(limit=limit, status=status)


@router.get("/inspections/{inspection_id}", response_model=InspectionResult)
def read_inspection(inspection_id: int) -> dict[str, object]:
    inspection = get_inspection(inspection_id)
    if inspection is None:
        raise HTTPException(status_code=404, detail="Inspection not found")
    return inspection


def _save_snapshot(frame, source_name: str) -> str:
    snapshot_dir = DATA_DIR / "snapshots"
    snapshot_dir.mkdir(parents=True, exist_ok=True)
    stem = Path(source_name).stem.replace(" ", "_")[:32] or "upload"
    filename = f"{stem}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S_%f')}.jpg"
    path = snapshot_dir / filename
    cv2.imwrite(str(path), frame)
    return str(Path("sample_data") / "snapshots" / filename)
