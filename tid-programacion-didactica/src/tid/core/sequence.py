"""Ordenamiento espacial de los marcadores detectados."""

from __future__ import annotations

from typing import Iterable

from .models import DetectedMarker


def order_left_to_right(markers: Iterable[DetectedMarker]) -> list[int]:
    """Devuelve los IDs ordenados por el centroide X (izquierda -> derecha)."""
    return [m.id for m in sorted(markers, key=lambda m: m.center_x)]
