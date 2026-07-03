from __future__ import annotations

from datetime import datetime
from pathlib import Path

import cv2
from fastapi import APIRouter, HTTPException

from app.database import DATA_DIR, get_tolerances, insert_inspection
from app.vision.classifier import classify_frame
from app.vision.utils import frame_to_data_url


router = APIRouter(prefix="/demo", tags=["demo"])


SAMPLE_PARTS = [
    {
        "id": "good_part",
        "filename": "good_part.png",
        "label": "Good round spacer",
        "expected_status": "PASS",
        "description": "Single centered circular workpiece in the expected inspection zone.",
    },
    {
        "id": "missing_hole",
        "filename": "missing_hole.png",
        "label": "Good rectangular housing",
        "expected_status": "PASS",
        "description": "Single rectangular part with a stable contour and clear position.",
    },
    {
        "id": "scratched_part",
        "filename": "scratched_part.png",
        "label": "Colored cap / variant",
        "expected_status": "PASS",
        "description": "Valid part variant identified by shape and material color cue.",
    },
    {
        "id": "oversized_part",
        "filename": "oversized_part.png",
        "label": "Oversized or too close",
        "expected_status": "FAIL",
        "description": "Part fills too much of the frame to pass the size check.",
    },
    {
        "id": "undersized_part",
        "filename": "undersized_part.png",
        "label": "Undersized or too far",
        "expected_status": "FAIL",
        "description": "Part is detected but below the inspectable size threshold.",
    },
    {
        "id": "rotated_part",
        "filename": "rotated_part.png",
        "label": "Mixed-bin condition",
        "expected_status": "REVIEW",
        "description": "Multiple workpieces trigger manual review instead of auto-pass.",
    },
]


@router.get("/samples")
def list_demo_samples() -> list[dict[str, str]]:
    return [
        {
            "id": sample["id"],
            "label": sample["label"],
            "expected_status": sample["expected_status"],
            "description": sample["description"],
        }
        for sample in SAMPLE_PARTS
    ]


@router.post("/samples/{sample_id}/inspect")
def inspect_demo_sample(sample_id: str) -> dict[str, object]:
    sample = next((item for item in SAMPLE_PARTS if item["id"] == sample_id), None)
    if sample is None:
        raise HTTPException(status_code=404, detail="Demo sample not found")

    path = DATA_DIR / sample["filename"]
    frame = cv2.imread(str(path))
    if frame is None:
        raise HTTPException(status_code=500, detail=f"Demo sample image is missing: {sample['filename']}")

    analysis = classify_frame(frame, get_tolerances())
    snapshot_path = _save_snapshot(analysis.annotated_frame, sample_id)
    stored = insert_inspection(analysis.to_create(snapshot_path=snapshot_path))
    return {
        "frame": frame_to_data_url(analysis.annotated_frame),
        "inspection": stored,
        "running": False,
    }


def _save_snapshot(frame, sample_id: str) -> str:
    snapshot_dir = DATA_DIR / "snapshots"
    snapshot_dir.mkdir(parents=True, exist_ok=True)
    filename = f"demo_{sample_id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S_%f')}.jpg"
    path = snapshot_dir / filename
    cv2.imwrite(str(path), frame)
    return str(Path("sample_data") / "snapshots" / filename)
