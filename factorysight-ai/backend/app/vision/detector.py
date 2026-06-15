from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np


@dataclass
class PreprocessedFrame:
    gray: np.ndarray
    blurred: np.ndarray
    threshold: np.ndarray
    edges: np.ndarray
    noise_score: float


@dataclass
class PartDetection:
    contour: np.ndarray
    area: float
    rect: tuple[tuple[float, float], tuple[float, float], float]
    box: np.ndarray
    x: int
    y: int
    w: int
    h: int
    center: tuple[int, int]
    confidence: float


def preprocess_frame(frame: np.ndarray) -> PreprocessedFrame:
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (7, 7), 0)
    threshold = cv2.adaptiveThreshold(
        blurred,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV,
        31,
        7,
    )
    kernel = np.ones((5, 5), np.uint8)
    threshold = cv2.morphologyEx(threshold, cv2.MORPH_CLOSE, kernel, iterations=2)
    threshold = cv2.morphologyEx(threshold, cv2.MORPH_OPEN, kernel, iterations=1)
    edges = cv2.Canny(blurred, 50, 150)
    noise_score = float(np.count_nonzero(edges) / edges.size)
    return PreprocessedFrame(
        gray=gray,
        blurred=blurred,
        threshold=threshold,
        edges=edges,
        noise_score=noise_score,
    )


def detect_parts(processed: PreprocessedFrame) -> list[PartDetection]:
    contours, _ = cv2.findContours(processed.threshold, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    frame_area = processed.threshold.shape[0] * processed.threshold.shape[1]
    detections: list[PartDetection] = []

    for contour in contours:
        area = cv2.contourArea(contour)
        if area < frame_area * 0.015:
            continue

        rect = cv2.minAreaRect(contour)
        box = cv2.boxPoints(rect).astype(int)
        x, y, w, h = cv2.boundingRect(contour)
        if w <= 8 or h <= 8:
            continue

        contour_area_ratio = min(1.0, area / max(float(w * h), 1.0))
        size_score = min(1.0, area / (frame_area * 0.18))
        confidence = round(0.45 + (0.35 * contour_area_ratio) + (0.2 * size_score), 2)
        center = (int(rect[0][0]), int(rect[0][1]))
        detections.append(
            PartDetection(
                contour=contour,
                area=float(area),
                rect=rect,
                box=box,
                x=x,
                y=y,
                w=w,
                h=h,
                center=center,
                confidence=confidence,
            )
        )

    detections.sort(key=lambda detection: detection.area, reverse=True)
    return detections
