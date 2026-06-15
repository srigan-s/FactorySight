from __future__ import annotations

import base64

import cv2
import numpy as np


def frame_to_data_url(frame: np.ndarray) -> str:
    ok, buffer = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 82])
    if not ok:
        raise ValueError("Could not encode frame")
    encoded = base64.b64encode(buffer).decode("ascii")
    return f"data:image/jpeg;base64,{encoded}"


def draw_label(frame: np.ndarray, text: str, origin: tuple[int, int], color: tuple[int, int, int]) -> None:
    x, y = origin
    font = cv2.FONT_HERSHEY_SIMPLEX
    scale = 0.65
    thickness = 2
    (text_width, text_height), baseline = cv2.getTextSize(text, font, scale, thickness)
    cv2.rectangle(
        frame,
        (x, y - text_height - baseline - 8),
        (x + text_width + 12, y + baseline),
        color,
        -1,
    )
    cv2.putText(frame, text, (x + 6, y - 6), font, scale, (255, 255, 255), thickness, cv2.LINE_AA)
