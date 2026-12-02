"""Salida a matriz de LEDs por GPIO (Raspberry Pi 5). PENDIENTE: ver roadmap.

Decisiones abiertas antes de implementar:
    * Tipo de matriz: WS2812/NeoPixel (1 pin de datos) vs. MAX7219 (SPI).
      Ojo: ``rpi_ws281x`` históricamente no es compatible con la Pi 5 (chip RP1);
      habrá que usar una librería con soporte explícito para Pi 5 (p. ej. vía SPI).
    * Tamaño de la matriz y cómo se mapea un "paso" del robot a celdas/animaciones.
    * Si el backend debe compartir el intérprete con el simulador (recomendado), de modo
      que ambas salidas ejecuten exactamente la misma semántica.
"""

from __future__ import annotations

from typing import Sequence

from .base import OutputBackend


class LedGridOutput(OutputBackend):
    def __init__(self, rows: int = 8, cols: int = 8) -> None:
        self.rows = rows
        self.cols = cols

    def run(self, commands: Sequence[int]) -> None:
        raise NotImplementedError("LedGridOutput aún no está implementado (ver roadmap).")
