from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Dict, Union

import cv2
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from app.database import DATA_DIR, get_tolerances, init_db, insert_inspection
from app.routes import config, demo, inspections, kpis
from app.vision.classifier import classify_frame
from app.vision.utils import frame_to_data_url
from app.vision.webcam import WebcamStream


app = FastAPI(
    title="Martinrea FactorySight QA",
    description="Real-time webcam computer vision classifier for factory quality inspection.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1|0\.0\.0\.0|10\.\d+\.\d+\.\d+|192\.168\.\d+\.\d+|172\.(1[6-9]|2\d|3[01])\.\d+\.\d+):5173",
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

webcam = WebcamStream()


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "Martinrea FactorySight QA"}


@app.get("/webcam/start")
def start_webcam() -> Dict[str, Union[str, bool]]:
    started = webcam.start()
    if not started:
        raise HTTPException(status_code=503, detail="Unable to open the default webcam")
    return {"running": True, "message": "Webcam stream started"}


@app.get("/webcam/stop")
def stop_webcam() -> Dict[str, Union[str, bool]]:
    webcam.stop()
    return {"running": False, "message": "Webcam stream stopped"}


@app.get("/webcam/frame")
def webcam_frame(log: bool = Query(default=False)) -> dict[str, object]:
    frame = webcam.read()
    if frame is None:
        raise HTTPException(status_code=503, detail="Webcam is not running or no frame is available")

    analysis = classify_frame(frame, get_tolerances())
    if log:
        snapshot_path = _save_snapshot(analysis.annotated_frame)
        inspection = insert_inspection(analysis.to_create(snapshot_path=snapshot_path))
    else:
        inspection = analysis.to_create(snapshot_path="live_preview").model_dump()
        inspection["id"] = 0

    return {
        "frame": frame_to_data_url(analysis.annotated_frame),
        "inspection": inspection,
        "running": webcam.is_running,
    }


def _save_snapshot(frame) -> str:
    snapshot_dir = DATA_DIR / "snapshots"
    snapshot_dir.mkdir(parents=True, exist_ok=True)
    filename = f"inspection_{datetime.utcnow().strftime('%Y%m%d_%H%M%S_%f')}.jpg"
    path = snapshot_dir / filename
    cv2.imwrite(str(path), frame)
    return str(Path("sample_data") / "snapshots" / filename)


app.include_router(inspections.router)
app.include_router(kpis.router)
app.include_router(config.router)
app.include_router(demo.router)
