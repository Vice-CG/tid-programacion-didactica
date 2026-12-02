"""Dibujo de información sobre el frame de cámara (marcadores, estado, pantalla de bloqueo)."""

from __future__ import annotations

from typing import Iterable

import cv2
import numpy as np

from ..core.models import DetectedMarker

FONT = cv2.FONT_HERSHEY_SIMPLEX


def draw_markers(frame: np.ndarray, markers: Iterable[DetectedMarker]) -> None:
    for m in markers:
        pts = m.corners.astype(np.int32).reshape(-1, 1, 2)
        cv2.polylines(frame, [pts], True, (0, 255, 0), 2)
        x, y = int(pts[0, 0, 0]), int(pts[0, 0, 1])
        cv2.putText(frame, str(m.id), (x, max(15, y - 8)), FONT, 0.6, (0, 0, 255), 2)


def draw_status(frame: np.ndarray, text: str, color=(0, 255, 0)) -> None:
    cv2.putText(frame, text, (10, 30), FONT, 0.7, color, 2)


def _put_centered(frame: np.ndarray, text: str, y: int, scale: float, color) -> None:
    (w, _), _ = cv2.getTextSize(text, FONT, scale, 2)
    x = max(0, (frame.shape[1] - w) // 2)
    cv2.putText(frame, text, (x, y), FONT, scale, color, 2)


def draw_lock_screen(frame: np.ndarray, seconds_remaining: int) -> None:
    """Oscurece el frame y pide retirar la ficha PLAY (modifica `frame` in situ)."""
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (frame.shape[1], frame.shape[0]), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)

    h = frame.shape[0]
    _put_centered(frame, "EJECUCION COMPLETADA", int(h * 0.375), 1.0, (0, 255, 255))
    _put_centered(frame, "RETIRE LA FICHA 'PLAY' (0)", int(h * 0.5), 1.0, (0, 255, 0))
    if seconds_remaining > 0:
        _put_centered(frame, f"Desbloqueo en {seconds_remaining}s...", int(h * 0.625), 1.0, (0, 165, 255))
