"""Prueba de integración: genera marcadores reales, los pega en una imagen y los detecta."""

import numpy as np
import pytest

cv2 = pytest.importorskip("cv2")

from tid.core.sequence import order_left_to_right  # noqa: E402
from tid.vision.detector import MarkerDetector  # noqa: E402


def _marker_image(marker_id: int, size: int = 120) -> np.ndarray:
    dictionary = (
        cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
        if hasattr(cv2.aruco, "ArucoDetector")
        else cv2.aruco.Dictionary_get(cv2.aruco.DICT_4X4_50)
    )
    if hasattr(cv2.aruco, "generateImageMarker"):
        return cv2.aruco.generateImageMarker(dictionary, marker_id, size)
    return cv2.aruco.drawMarker(dictionary, marker_id, size)


def test_detects_and_orders_markers_left_to_right():
    canvas = np.full((300, 700), 255, dtype=np.uint8)
    placements = {5: 480, 2: 40, 7: 260}  # id -> x (queda 2, 7, 5)
    for marker_id, x in placements.items():
        canvas[90:210, x:x + 120] = _marker_image(marker_id)
    frame = cv2.cvtColor(canvas, cv2.COLOR_GRAY2BGR)

    markers = MarkerDetector().detect(frame)

    assert order_left_to_right(markers) == [2, 7, 5]


def test_empty_frame_returns_no_markers():
    frame = np.full((240, 320, 3), 255, dtype=np.uint8)
    assert MarkerDetector().detect(frame) == []
