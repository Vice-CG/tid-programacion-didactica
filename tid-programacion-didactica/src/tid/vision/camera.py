"""Wrapper de cv2.VideoCapture con el backend correcto según la plataforma."""

from __future__ import annotations

from typing import Optional, Tuple

import cv2
import numpy as np

from ..config import CameraConfig


class CameraError(RuntimeError):
    pass


class Camera:
    def __init__(self, config: CameraConfig) -> None:
        self.config = config
        self._cap: Optional[cv2.VideoCapture] = None

    def open(self) -> "Camera":
        cfg = self.config
        cap = cv2.VideoCapture(cfg.index, cfg.backend)
        if not cap.isOpened():
            cap.release()
            cap = cv2.VideoCapture(cfg.index)  # plan B: backend automático
            if not cap.isOpened():
                raise CameraError(
                    f"No se pudo abrir la cámara en el índice {cfg.index}. "
                    "Prueba con --camera 0, 1 o 2."
                )
        cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*cfg.fourcc))
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, cfg.width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, cfg.height)
        cap.set(cv2.CAP_PROP_FPS, cfg.fps)
        self._cap = cap
        return self

    def read(self) -> Tuple[bool, Optional[np.ndarray]]:
        assert self._cap is not None, "Camera.open() no fue llamado"
        return self._cap.read()

    def flush(self, frames: int) -> None:
        """Descarta frames viejos acumulados en el buffer (evita lecturas fantasma)."""
        assert self._cap is not None
        for _ in range(frames):
            self._cap.grab()

    def release(self) -> None:
        if self._cap is not None:
            self._cap.release()
            self._cap = None

    def __enter__(self) -> "Camera":
        return self.open()

    def __exit__(self, *exc) -> None:
        self.release()
