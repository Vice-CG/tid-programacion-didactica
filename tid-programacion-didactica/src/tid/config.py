"""Configuración central. Los valores por defecto se adaptan a la plataforma."""

from __future__ import annotations

import sys
from dataclasses import dataclass, field

import cv2


def default_backend() -> int:
    """Backend de captura: DirectShow en Windows, V4L2 en Linux (Raspberry Pi)."""
    if sys.platform.startswith("win"):
        return cv2.CAP_DSHOW
    if sys.platform.startswith("linux"):
        return cv2.CAP_V4L2
    return cv2.CAP_ANY


@dataclass(frozen=True)
class CameraConfig:
    index: int = 0
    width: int = 640
    height: int = 480
    fps: int = 30
    fourcc: str = "MJPG"
    backend: int = field(default_factory=default_backend)


@dataclass(frozen=True)
class AppConfig:
    camera: CameraConfig = field(default_factory=CameraConfig)
    cooldown_s: float = 5.0       # bloqueo mínimo tras ejecutar
    flush_frames: int = 15        # frames descartados tras ejecutar (vaciar buffer)
    window_title: str = "TID - Motor de Vision"
