"""Backends de salida: simulador gráfico (hoy) y matriz de LEDs (Raspberry Pi 5)."""

from .base import OutputBackend
from .led_grid import LedGridOutput
from .simulator import GridSimulator

__all__ = ["OutputBackend", "GridSimulator", "LedGridOutput"]
