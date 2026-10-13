"""Detector ArUco compatible con OpenCV < 4.7 y >= 4.7."""

from __future__ import annotations

import cv2
import numpy as np

from ..core.models import DetectedMarker


class MarkerDetector:
    def __init__(self, dictionary_id: int = cv2.aruco.DICT_4X4_50) -> None:
        self._new_api = hasattr(cv2.aruco, "ArucoDetector")  # OpenCV >= 4.7
        if self._new_api:
            self._dict = cv2.aruco.getPredefinedDictionary(dictionary_id)
            self._params = cv2.aruco.DetectorParameters()
            # El detector se crea una sola vez (el prototipo lo recreaba en cada frame).
            self._detector = cv2.aruco.ArucoDetector(self._dict, self._params)
        else:
            self._dict = cv2.aruco.Dictionary_get(dictionary_id)
            self._params = cv2.aruco.DetectorParameters_create()

    def detect(self, frame: np.ndarray) -> list[DetectedMarker]:
        if self._new_api:
            corners, ids, _ = self._detector.detectMarkers(frame)
        else:
            corners, ids, _ = cv2.aruco.detectMarkers(frame, self._dict, parameters=self._params)

        if ids is None:
            return []
        # np.ravel evita diferencias de forma de `ids` entre versiones/plataformas.
        return [
            DetectedMarker(id=int(i), corners=np.asarray(c, dtype=np.float32).reshape(4, 2))
            for i, c in zip(np.ravel(ids), corners)
        ]
