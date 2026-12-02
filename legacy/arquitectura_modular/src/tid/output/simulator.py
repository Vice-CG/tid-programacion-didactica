"""Simulador gráfico 2D: anima el recorrido del robot sobre una cuadrícula (OpenCV)."""

from __future__ import annotations

from typing import Sequence

import cv2
import numpy as np

from ..core.blocks import LOGIC_BLOCKS, Block
from .base import OutputBackend


class GridSimulator(OutputBackend):
    WINDOW = "Simulador de Ejecucion"

    def __init__(self, canvas: int = 500, step: int = 50, step_delay_ms: int = 800) -> None:
        self.canvas = canvas
        self.step = step
        self.step_delay_ms = step_delay_ms

    def _blank_map(self) -> np.ndarray:
        mapa = np.ones((self.canvas, self.canvas, 3), dtype=np.uint8) * 255
        for i in range(0, self.canvas, self.step):
            cv2.line(mapa, (i, 0), (i, self.canvas), (220, 220, 220), 1)
            cv2.line(mapa, (0, i), (self.canvas, i), (220, 220, 220), 1)
        return mapa

    def run(self, commands: Sequence[int]) -> None:
        mapa = self._blank_map()
        x = y = self.canvas // 2
        angulo = 0  # 0 = derecha

        cv2.circle(mapa, (x, y), 10, (0, 0, 255), -1)
        cv2.imshow(self.WINDOW, mapa)
        cv2.waitKey(500)

        for cmd in commands:
            x_ant, y_ant = x, y

            if cmd == Block.AVANZAR:
                x += int(self.step * np.cos(np.radians(angulo)))
                y -= int(self.step * np.sin(np.radians(angulo)))
                cv2.line(mapa, (x_ant, y_ant), (x, y), (255, 0, 0), 4)
            elif cmd == Block.GIRAR_DERECHA:
                angulo -= 90
            elif cmd == Block.GIRAR_IZQUIERDA:
                angulo += 90
            elif cmd in LOGIC_BLOCKS:
                # Aún no se interpreta: solo se informa que el bloque fue leído.
                cv2.putText(mapa, f"Leyendo logica: ID {int(cmd)}", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 150, 0), 2)

            cv2.circle(mapa, (x, y), 8, (255, 0, 0), -1)
            cv2.imshow(self.WINDOW, mapa)
            cv2.waitKey(self.step_delay_ms)

            cv2.rectangle(mapa, (0, 0), (self.canvas, 40), (255, 255, 255), -1)

        cv2.circle(mapa, (x, y), 10, (0, 255, 0), -1)  # punto final
        cv2.imshow(self.WINDOW, mapa)
        cv2.waitKey(2000)
        self.close()

    def close(self) -> None:
        try:
            cv2.destroyWindow(self.WINDOW)
        except cv2.error:
            pass
