from __future__ import annotations

import numpy as np


def dimensions_mm(box: np.ndarray, pixel_to_mm: float) -> tuple[float, float]:
    points = box.astype("float32")
    edge_lengths = [
        float(np.linalg.norm(points[0] - points[1])),
        float(np.linalg.norm(points[1] - points[2])),
        float(np.linalg.norm(points[2] - points[3])),
        float(np.linalg.norm(points[3] - points[0])),
    ]
    long_edge = max(edge_lengths)
    short_edge = min(edge_lengths)
    return long_edge * pixel_to_mm, short_edge * pixel_to_mm


def rotation_degrees(rect: tuple[tuple[float, float], tuple[float, float], float]) -> float:
    (_center, (width, height), angle) = rect
    if width < height:
        normalized = angle - 90
    else:
        normalized = angle
    if normalized > 45:
        normalized -= 90
    if normalized < -45:
        normalized += 90
    return float(normalized)
