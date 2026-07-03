from __future__ import annotations

import threading
from typing import Optional

import cv2
import numpy as np


class WebcamStream:
    def __init__(self, camera_index: int = 0) -> None:
        self.camera_index = camera_index
        self._capture: Optional[cv2.VideoCapture] = None
        self._lock = threading.Lock()

    @property
    def is_running(self) -> bool:
        return self._capture is not None and self._capture.isOpened()

    def start(self) -> bool:
        with self._lock:
            if self.is_running:
                return True
            capture = cv2.VideoCapture(self.camera_index)
            if not capture.isOpened():
                capture.release()
                return False
            capture.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 360)
            capture.set(cv2.CAP_PROP_FPS, 30)
            self._capture = capture
            return True

    def stop(self) -> None:
        with self._lock:
            if self._capture is not None:
                self._capture.release()
            self._capture = None

    def read(self) -> Optional[np.ndarray]:
        with self._lock:
            if not self.is_running or self._capture is None:
                return None
            ok, frame = self._capture.read()
            if not ok:
                return None
            return frame
