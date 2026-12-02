"""Tipos de datos compartidos entre visión y lógica."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class DetectedMarker:
    """Un marcador ArUco detectado en un frame.

    Attributes:
        id: identificador del marcador (ver ``tid.core.blocks.Block``).
        corners: array (4, 2) con las esquinas en píxeles.
    """

    id: int
    corners: np.ndarray

    @property
    def center_x(self) -> float:
        return float(np.mean(self.corners[:, 0]))

    @property
    def center_y(self) -> float:
        return float(np.mean(self.corners[:, 1]))
