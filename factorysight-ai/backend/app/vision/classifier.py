from __future__ import annotations

import time
from dataclasses import dataclass
from datetime import datetime

import cv2
import numpy as np

from app.models import InspectionCreate, InspectionStatus, Measurements, ToleranceConfig
from app.vision.defects import detect_holes, detect_scratches
from app.vision.detector import PartDetection, detect_parts, preprocess_frame
from app.vision.measurements import dimensions_mm, rotation_degrees
from app.vision.utils import draw_label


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


def classify_frame(frame: np.ndarray, config: ToleranceConfig) -> InspectionAnalysis:
    start = time.perf_counter()
    annotated = frame.copy()
    processed = preprocess_frame(frame)
    detections = detect_parts(processed)
    defects: list[str] = []
    measurements = Measurements()
    status: InspectionStatus = "REVIEW"
    confidence = 0.35

    if processed.noise_score > 0.23:
        defects.append("noisy_image")

    valid_detections = [detection for detection in detections if detection.area >= 1200]

    if not valid_detections:
        defects.append("no_part_detected")
        _draw_status_banner(annotated, "REVIEW", "No valid part detected")
    elif len(valid_detections) > 1:
        defects.append("multiple_parts_detected")
        for detection in valid_detections:
            _draw_detection(annotated, detection, "REVIEW")
        confidence = 0.48
    else:
        detection = valid_detections[0]
        measurements = _measure_part(frame, detection, config)
        defects.extend(_evaluate_measurements(measurements, config))

        scratch_detected = detect_scratches(frame, detection)
        if scratch_detected:
            defects.append("major_scratch")

        hole_count = detect_holes(frame, detection)
        measurements.hole_count = hole_count
        if hole_count < config.required_hole_count:
            defects.append("missing_hole")

        if _part_touches_border(frame, detection):
            defects.append("partial_part")

        review_defects = {"partial_part", "noisy_image"}
        fail_defects = set(defects) - review_defects
        if any(defect in review_defects for defect in defects):
            status = "REVIEW"
            confidence = 0.58
        elif fail_defects:
            status = "FAIL"
            confidence = 0.84
        else:
            status = "PASS"
            confidence = 0.94

        _draw_detection(annotated, detection, status)
        _draw_measurements(annotated, measurements)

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


def _measure_part(frame: np.ndarray, detection: PartDetection, config: ToleranceConfig) -> Measurements:
    width_mm, height_mm = dimensions_mm(detection.box, config.pixel_to_mm)
    angle = rotation_degrees(detection.rect)
    moments = cv2.moments(detection.contour)
    if moments["m00"]:
        centroid_x = int(moments["m10"] / moments["m00"])
        centroid_y = int(moments["m01"] / moments["m00"])
    else:
        centroid_x = detection.x + detection.w // 2
        centroid_y = detection.y + detection.h // 2

    return Measurements(
        width_mm=round(width_mm, 2),
        height_mm=round(height_mm, 2),
        hole_count=0,
        rotation_deg=round(angle, 2),
        centroid_x=centroid_x,
        centroid_y=centroid_y,
    )


def _evaluate_measurements(measurements: Measurements, config: ToleranceConfig) -> list[str]:
    defects: list[str] = []
    if measurements.width_mm is not None:
        lower = config.expected_width_mm - config.width_tolerance_mm
        upper = config.expected_width_mm + config.width_tolerance_mm
        if measurements.width_mm < lower:
            defects.append("undersized_width")
        elif measurements.width_mm > upper:
            defects.append("oversized_width")

    if measurements.height_mm is not None:
        lower = config.expected_height_mm - config.height_tolerance_mm
        upper = config.expected_height_mm + config.height_tolerance_mm
        if measurements.height_mm < lower:
            defects.append("undersized_height")
        elif measurements.height_mm > upper:
            defects.append("oversized_height")

    if measurements.rotation_deg is not None and abs(measurements.rotation_deg) > config.max_rotation_deg:
        defects.append("rotation_out_of_tolerance")
    return defects


def _draw_detection(frame: np.ndarray, detection: PartDetection, status: InspectionStatus) -> None:
    color = {"PASS": (46, 204, 113), "FAIL": (52, 73, 235), "REVIEW": (0, 196, 255)}[status]
    cv2.drawContours(frame, [detection.box], 0, color, 3)
    cv2.circle(frame, detection.center, 5, color, -1)
    draw_label(frame, f"{status} {detection.confidence:.2f}", (detection.x, max(24, detection.y - 10)), color)


def _draw_measurements(frame: np.ndarray, measurements: Measurements) -> None:
    lines = [
        f"W: {measurements.width_mm or 0:.1f} mm",
        f"H: {measurements.height_mm or 0:.1f} mm",
        f"Holes: {measurements.hole_count}",
        f"Rot: {measurements.rotation_deg or 0:.1f} deg",
    ]
    for index, line in enumerate(lines):
        cv2.putText(frame, line, (16, 32 + index * 24), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (20, 20, 20), 3)
        cv2.putText(frame, line, (16, 32 + index * 24), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (255, 255, 255), 1)


def _draw_status_banner(frame: np.ndarray, status: InspectionStatus, message: str) -> None:
    color = {"PASS": (46, 204, 113), "FAIL": (52, 73, 235), "REVIEW": (0, 196, 255)}[status]
    draw_label(frame, f"{status}: {message}", (16, 34), color)


def _draw_footer(frame: np.ndarray, defects: list[str]) -> None:
    defect_text = "Defects: " + (", ".join(defects) if defects else "none")
    cv2.putText(
        frame,
        defect_text[:90],
        (16, frame.shape[0] - 18),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (20, 20, 20),
        3,
    )
    cv2.putText(
        frame,
        defect_text[:90],
        (16, frame.shape[0] - 18),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (245, 245, 245),
        1,
    )


def _part_touches_border(frame: np.ndarray, detection: PartDetection) -> bool:
    height, width = frame.shape[:2]
    margin = 8
    return (
        detection.x <= margin
        or detection.y <= margin
        or detection.x + detection.w >= width - margin
        or detection.y + detection.h >= height - margin
    )
