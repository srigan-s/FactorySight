from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Optional

from app.models import InspectionCreate, ToleranceConfig


APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "sample_data"
DB_PATH = DATA_DIR / "factorysight.db"


DEFAULT_TOLERANCES = ToleranceConfig(
    expected_width_mm=85.0,
    expected_height_mm=45.0,
    width_tolerance_mm=3.0,
    height_tolerance_mm=3.0,
    required_hole_count=2,
    max_rotation_deg=8.0,
    pixel_to_mm=0.5,
)


def get_connection() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS inspections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                status TEXT NOT NULL,
                confidence REAL NOT NULL,
                defects TEXT NOT NULL,
                width_mm REAL,
                height_mm REAL,
                hole_count INTEGER,
                rotation_deg REAL,
                centroid_x INTEGER,
                centroid_y INTEGER,
                cycle_time_sec REAL NOT NULL,
                snapshot_path TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tolerance_config (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                expected_width_mm REAL NOT NULL,
                expected_height_mm REAL NOT NULL,
                width_tolerance_mm REAL NOT NULL,
                height_tolerance_mm REAL NOT NULL,
                required_hole_count INTEGER NOT NULL,
                max_rotation_deg REAL NOT NULL,
                pixel_to_mm REAL NOT NULL
            )
            """
        )
        conn.execute(
            """
            INSERT OR IGNORE INTO tolerance_config (
                id,
                expected_width_mm,
                expected_height_mm,
                width_tolerance_mm,
                height_tolerance_mm,
                required_hole_count,
                max_rotation_deg,
                pixel_to_mm
            )
            VALUES (1, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                DEFAULT_TOLERANCES.expected_width_mm,
                DEFAULT_TOLERANCES.expected_height_mm,
                DEFAULT_TOLERANCES.width_tolerance_mm,
                DEFAULT_TOLERANCES.height_tolerance_mm,
                DEFAULT_TOLERANCES.required_hole_count,
                DEFAULT_TOLERANCES.max_rotation_deg,
                DEFAULT_TOLERANCES.pixel_to_mm,
            ),
        )
        conn.commit()


def get_tolerances() -> ToleranceConfig:
    init_db()
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM tolerance_config WHERE id = 1").fetchone()
    if row is None:
        return DEFAULT_TOLERANCES
    return ToleranceConfig(**dict(row))


def update_tolerances(config: ToleranceConfig) -> ToleranceConfig:
    init_db()
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE tolerance_config
            SET expected_width_mm = ?,
                expected_height_mm = ?,
                width_tolerance_mm = ?,
                height_tolerance_mm = ?,
                required_hole_count = ?,
                max_rotation_deg = ?,
                pixel_to_mm = ?
            WHERE id = 1
            """,
            (
                config.expected_width_mm,
                config.expected_height_mm,
                config.width_tolerance_mm,
                config.height_tolerance_mm,
                config.required_hole_count,
                config.max_rotation_deg,
                config.pixel_to_mm,
            ),
        )
        conn.commit()
    return config


def insert_inspection(result: InspectionCreate) -> dict[str, Any]:
    init_db()
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO inspections (
                timestamp,
                status,
                confidence,
                defects,
                width_mm,
                height_mm,
                hole_count,
                rotation_deg,
                centroid_x,
                centroid_y,
                cycle_time_sec,
                snapshot_path
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                result.timestamp,
                result.status,
                result.confidence,
                json.dumps(result.defects),
                result.measurements.width_mm,
                result.measurements.height_mm,
                result.measurements.hole_count,
                result.measurements.rotation_deg,
                result.measurements.centroid_x,
                result.measurements.centroid_y,
                result.cycle_time_sec,
                result.snapshot_path,
            ),
        )
        conn.commit()
        inserted_id = int(cursor.lastrowid)
    stored = get_inspection(inserted_id)
    if stored is None:
        raise RuntimeError("Inspection insert succeeded but row could not be read back")
    return stored


def _row_to_inspection(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "timestamp": row["timestamp"],
        "status": row["status"],
        "confidence": row["confidence"],
        "defects": json.loads(row["defects"] or "[]"),
        "measurements": {
            "width_mm": row["width_mm"],
            "height_mm": row["height_mm"],
            "hole_count": row["hole_count"],
            "rotation_deg": row["rotation_deg"],
            "centroid_x": row["centroid_x"],
            "centroid_y": row["centroid_y"],
        },
        "cycle_time_sec": row["cycle_time_sec"],
        "snapshot_path": row["snapshot_path"],
    }


def list_inspections(limit: int = 200, status: Optional[str] = None) -> list[dict[str, Any]]:
    init_db()
    params: list[Any] = []
    query = "SELECT * FROM inspections"
    if status:
        query += " WHERE status = ?"
        params.append(status.upper())
    query += " ORDER BY timestamp DESC LIMIT ?"
    params.append(limit)

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
    return [_row_to_inspection(row) for row in rows]


def get_inspection(inspection_id: int) -> Optional[dict[str, Any]]:
    init_db()
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM inspections WHERE id = ?", (inspection_id,)).fetchone()
    return _row_to_inspection(row) if row else None


def get_kpis() -> dict[str, Any]:
    init_db()
    with get_connection() as conn:
        rows = conn.execute("SELECT status, defects, cycle_time_sec FROM inspections").fetchall()

    total = len(rows)
    pass_count = sum(1 for row in rows if row["status"] == "PASS")
    fail_count = sum(1 for row in rows if row["status"] == "FAIL")
    review_count = sum(1 for row in rows if row["status"] == "REVIEW")
    defect_counts: dict[str, int] = {}
    cycle_times = [float(row["cycle_time_sec"]) for row in rows]

    for row in rows:
        for defect in json.loads(row["defects"] or "[]"):
            defect_counts[defect] = defect_counts.get(defect, 0) + 1

    pass_rate = (pass_count / total * 100.0) if total else 0.0
    defect_rate = (fail_count / total * 100.0) if total else 0.0
    average_cycle_time = (sum(cycle_times) / len(cycle_times)) if cycle_times else 0.0
    most_common_defect = max(defect_counts, key=defect_counts.get) if defect_counts else "none"

    return {
        "total_inspections": total,
        "pass_count": pass_count,
        "fail_count": fail_count,
        "review_count": review_count,
        "pass_rate": round(pass_rate, 1),
        "defect_rate": round(defect_rate, 1),
        "average_cycle_time_sec": round(average_cycle_time, 2),
        "most_common_defect": most_common_defect,
    }
