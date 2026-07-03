from __future__ import annotations

import time
from dataclasses import dataclass
from datetime import datetime

import cv2
import numpy as np

from app.models import InspectionCreate, InspectionStatus, Measurements, ToleranceConfig
from app.vision.utils import draw_label


MIN_OBJECT_AREA_RATIO = 0.018
MAX_OBJECT_AREA_RATIO = 0.58


@dataclass
class InspectionAnalysis:
    timestamp: str
    status: InspectionStatus
    confidence: float
    defects: list[str]
    measurements: Measurements
    cycle_time_sec: float
    annotated_frame: np.ndarray

    def to_create(self, snapshot_path: str) -> InspectionCreate:
        return InspectionCreate(
            timestamp=self.timestamp,
            status=self.status,
            confidence=self.confidence,
            defects=self.defects,
            measurements=self.measurements,
            cycle_time_sec=self.cycle_time_sec,
            snapshot_path=snapshot_path,
        )


@dataclass
class ObjectDetection:
    contour: np.ndarray
    area: float
    x: int
    y: int
    w: int
    h: int
    center: tuple[int, int]
    box: np.ndarray
    angle: float
    shape: str
    color: str
    confidence: float


def classify_frame(frame: np.ndarray, config: ToleranceConfig) -> InspectionAnalysis:
    start = time.perf_counter()
    annotated = frame.copy()
    detections = _detect_factory_parts(frame)
    defects: list[str] = []
    measurements = Measurements()
    status: InspectionStatus = "REVIEW"
    confidence = 0.35

    if not detections:
        defects.append("no_part_detected")
        _draw_status_banner(annotated, "REVIEW", "Place one workpiece in the inspection zone")
    elif len(detections) > 1:
        defects.append("multiple_parts_detected")
        for detection in detections[:4]:
            _draw_detection(annotated, detection, "REVIEW")
        confidence = 0.55
        _draw_status_banner(annotated, "REVIEW", "Only one workpiece should be in the station")
    else:
        detection = detections[0]
        measurements = _measure_object(detection, config)
        frame_area = frame.shape[0] * frame.shape[1]
        area_ratio = detection.area / frame_area

        defects.append(f"part_profile_{detection.shape}")
        defects.append(f"material_cue_{detection.color}")

        if area_ratio < MIN_OBJECT_AREA_RATIO:
            defects.append("undersized_or_too_far")
            status = "FAIL"
            confidence = 0.74
        elif area_ratio > MAX_OBJECT_AREA_RATIO:
            defects.append("oversized_or_too_close")
            status = "FAIL"
            confidence = 0.76
        elif _object_touches_border(frame, detection):
            defects.append("partial_part")
            status = "REVIEW"
            confidence = 0.64
        else:
            status = "PASS"
            confidence = max(0.82, detection.confidence)

        _draw_detection(annotated, detection, status)
        _draw_object_panel(annotated, detection, measurements, area_ratio)

    cycle_time = time.perf_counter() - start
    _draw_footer(annotated, defects)
    return InspectionAnalysis(
        timestamp=datetime.utcnow().isoformat(timespec="seconds"),
        status=status,
        confidence=round(confidence, 2),
        defects=defects,
        measurements=measurements,
        cycle_time_sec=round(cycle_time, 3),
        annotated_frame=annotated,
    )


def _detect_factory_parts(frame: np.ndarray) -> list[ObjectDetection]:
    small, scale_x, scale_y = _resize_for_detection(frame, target_width=480)
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)

    saturation_mask = cv2.inRange(hsv[:, :, 1], 45, 255)
    dark_mask = cv2.inRange(gray, 0, 105)
    mask = cv2.bitwise_or(saturation_mask, dark_mask)

    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    small_area = small.shape[0] * small.shape[1]
    detections: list[ObjectDetection] = []

    for contour in contours:
        area = cv2.contourArea(contour)
        if area < small_area * 0.003:
            continue

        x, y, w, h = cv2.boundingRect(contour)
        if w < 14 or h < 14:
            continue

        contour = _scale_contour(contour, scale_x, scale_y)
        area = cv2.contourArea(contour)
        x, y, w, h = cv2.boundingRect(contour)
        rect = cv2.minAreaRect(contour)
        box = cv2.boxPoints(rect).astype(int)
        center = (x + w // 2, y + h // 2)
        shape = _classify_shape(contour, w, h)
        color = _classify_color(frame, contour)
        fill_ratio = min(1.0, area / max(float(w * h), 1.0))
        confidence = round(0.62 + min(0.3, fill_ratio * 0.3), 2)
        detections.append(
            ObjectDetection(
                contour=contour,
                area=float(area),
                x=x,
                y=y,
                w=w,
                h=h,
                center=center,
                box=box,
                angle=float(rect[2]),
                shape=shape,
                color=color,
                confidence=confidence,
            )
        )

    detections.sort(key=lambda detection: detection.area, reverse=True)
    return detections


def _resize_for_detection(frame: np.ndarray, target_width: int) -> tuple[np.ndarray, float, float]:
    height, width = frame.shape[:2]
    if width <= target_width:
        return frame, 1.0, 1.0
    scale = target_width / width
    resized = cv2.resize(frame, (target_width, int(height * scale)), interpolation=cv2.INTER_AREA)
    return resized, width / target_width, height / resized.shape[0]


def _scale_contour(contour: np.ndarray, scale_x: float, scale_y: float) -> np.ndarray:
    scaled = contour.astype(np.float32)
    scaled[:, :, 0] *= scale_x
    scaled[:, :, 1] *= scale_y
    return scaled.astype(np.int32)


def _classify_shape(contour: np.ndarray, width: int, height: int) -> str:
    perimeter = cv2.arcLength(contour, True)
    if perimeter <= 0:
        return "unknown"

    area = cv2.contourArea(contour)
    circularity = 4 * np.pi * area / (perimeter * perimeter)
    aspect_ratio = width / max(float(height), 1.0)
    approx = cv2.approxPolyDP(contour, 0.035 * perimeter, True)

    if circularity > 0.72 and 0.72 <= aspect_ratio <= 1.38:
        return "round"
    if len(approx) <= 5:
        return "rectangular"
    if aspect_ratio > 2.1 or aspect_ratio < 0.48:
        return "long"
    return "irregular"


def _classify_color(frame: np.ndarray, contour: np.ndarray) -> str:
    mask = np.zeros(frame.shape[:2], dtype=np.uint8)
    cv2.drawContours(mask, [contour], 0, 255, -1)
    mean_bgr = cv2.mean(frame, mask=mask)[:3]
    sample = np.uint8([[mean_bgr]])
    hue, saturation, value = cv2.cvtColor(sample, cv2.COLOR_BGR2HSV)[0][0]

    if value <= 95:
        return "dark"
    if saturation < 45:
        return "light"
    if hue < 12 or hue >= 165:
        return "red"
    if hue < 28:
        return "orange"
    if hue < 42:
        return "yellow"
    if hue < 86:
        return "green"
    if hue < 132:
        return "blue"
    return "purple"


def _measure_object(detection: ObjectDetection, config: ToleranceConfig) -> Measurements:
    return Measurements(
        width_mm=round(detection.w * config.pixel_to_mm, 2),
        height_mm=round(detection.h * config.pixel_to_mm, 2),
        hole_count=0,
        rotation_deg=round(_normalize_angle(detection.angle), 2),
        centroid_x=detection.center[0],
        centroid_y=detection.center[1],
    )


def _normalize_angle(angle: float) -> float:
    if angle < -45:
        angle += 90
    if angle > 45:
        angle -= 90
    return angle


def _draw_detection(frame: np.ndarray, detection: ObjectDetection, status: InspectionStatus) -> None:
    color = {"PASS": (46, 204, 113), "FAIL": (52, 73, 235), "REVIEW": (0, 196, 255)}[status]
    cv2.drawContours(frame, [detection.box], 0, color, 3)
    cv2.circle(frame, detection.center, 5, color, -1)
    label = f"{status}: {detection.color} {detection.shape} part"
    draw_label(frame, label, (detection.x, max(28, detection.y - 8)), color)


def _draw_object_panel(
    frame: np.ndarray,
    detection: ObjectDetection,
    measurements: Measurements,
    area_ratio: float,
) -> None:
    lines = [
        f"Part: {detection.color} {detection.shape}",
        f"Size: {measurements.width_mm or 0:.1f} x {measurements.height_mm or 0:.1f} mm",
        f"Center: {measurements.centroid_x}, {measurements.centroid_y}",
        f"Frame fill: {area_ratio * 100:.1f}%",
    ]
    for index, line in enumerate(lines):
        cv2.putText(frame, line, (16, 32 + index * 24), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (20, 20, 20), 3)
        cv2.putText(frame, line, (16, 32 + index * 24), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (255, 255, 255), 1)


def _draw_status_banner(frame: np.ndarray, status: InspectionStatus, message: str) -> None:
    color = {"PASS": (46, 204, 113), "FAIL": (52, 73, 235), "REVIEW": (0, 196, 255)}[status]
    draw_label(frame, f"{status}: {message}", (16, 34), color)


def _draw_footer(frame: np.ndarray, defects: list[str]) -> None:
    label = "Checks: " + (", ".join(defects) if defects else "ready")
    cv2.putText(frame, label[:96], (16, frame.shape[0] - 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (20, 20, 20), 3)
    cv2.putText(frame, label[:96], (16, frame.shape[0] - 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (245, 245, 245), 1)


def _object_touches_border(frame: np.ndarray, detection: ObjectDetection) -> bool:
    height, width = frame.shape[:2]
    margin = 10
    return (
        detection.x <= margin
        or detection.y <= margin
        or detection.x + detection.w >= width - margin
        or detection.y + detection.h >= height - margin
    )
