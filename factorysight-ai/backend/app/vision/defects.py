from __future__ import annotations

import cv2
import numpy as np

from app.vision.detector import PartDetection


def detect_holes(frame: np.ndarray, detection: PartDetection) -> int:
    roi = _part_roi(frame, detection)
    if roi.size == 0:
        return 0

    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    _, bright_regions = cv2.threshold(gray, 185, 255, cv2.THRESH_BINARY)
    contours, _ = cv2.findContours(bright_regions, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    hole_count = 0
    roi_area = roi.shape[0] * roi.shape[1]
    for contour in contours:
        area = cv2.contourArea(contour)
        if area < 60 or area > roi_area * 0.12:
            continue
        perimeter = cv2.arcLength(contour, True)
        if perimeter == 0:
            continue
        circularity = 4.0 * np.pi * area / (perimeter * perimeter)
        if circularity > 0.55:
            hole_count += 1
    return hole_count


def detect_scratches(frame: np.ndarray, detection: PartDetection) -> bool:
    roi = _part_roi(frame, detection, inset=8)
    if roi.size == 0:
        return False

    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    dark_mask = cv2.inRange(gray, 0, 70)
    edges = cv2.Canny(dark_mask, 50, 150)
    min_line_length = max(24, int(min(roi.shape[:2]) * 0.35))
    lines = cv2.HoughLinesP(
        edges,
        rho=1,
        theta=np.pi / 180,
        threshold=22,
        minLineLength=min_line_length,
        maxLineGap=8,
    )
    if lines is None:
        return False

    for line in lines:
        x1, y1, x2, y2 = line[0]
        length = float(np.hypot(x2 - x1, y2 - y1))
        if length >= min_line_length:
            return True
    return False


def _part_roi(frame: np.ndarray, detection: PartDetection, inset: int = 4) -> np.ndarray:
    height, width = frame.shape[:2]
    x1 = max(0, detection.x + inset)
    y1 = max(0, detection.y + inset)
    x2 = min(width, detection.x + detection.w - inset)
    y2 = min(height, detection.y + detection.h - inset)
    return frame[y1:y2, x1:x2]
