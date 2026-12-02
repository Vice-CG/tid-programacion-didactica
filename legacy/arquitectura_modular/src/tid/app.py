"""Aplicación principal: cámara -> detector -> orden espacial -> compuerta PLAY -> salida."""

from __future__ import annotations

import time

import cv2

from .config import AppConfig
from .core.blocks import describe
from .core.sequence import order_left_to_right
from .core.state_machine import ExecutionGate
from .output.base import OutputBackend
from .vision import overlay
from .vision.camera import Camera
from .vision.detector import MarkerDetector


class TangibleApp:
    def __init__(self, config: AppConfig, output: OutputBackend) -> None:
        self.config = config
        self.output = output
        self.camera = Camera(config.camera)
        self.detector = MarkerDetector()
        self.gate = ExecutionGate(cooldown=config.cooldown_s)

    def run(self) -> None:
        print("Motor de visión iniciado. Presiona 'Q' para salir.")
        with self.camera:
            try:
                self._loop()
            finally:
                self.output.close()
                cv2.destroyAllWindows()

    def _loop(self) -> None:
        while True:
            ok, frame = self.camera.read()
            if not ok:
                break

            markers = self.detector.detect(frame)
            ids = order_left_to_right(markers)
            overlay.draw_markers(frame, markers)

            commands = self.gate.update(ids, time.monotonic())
            if commands is not None:
                self._execute(commands)

            if self.gate.locked:
                overlay.draw_lock_screen(frame, self.gate.seconds_remaining(time.monotonic()))
            elif ids:
                overlay.draw_status(frame, "LEYENDO MESA...")
            else:
                overlay.draw_status(frame, "Mesa vacia", color=(100, 100, 100))

            cv2.imshow(self.config.window_title, frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    def _execute(self, commands: list[int]) -> None:
        print("\n--- SECUENCIA DETECTADA ---")
        if not commands:
            print("  [Secuencia vacía]")
        else:
            for cmd in commands:
                print(f"-> {describe(cmd)}")
            self.output.run(commands)
        print("---------------------------\n")

        # El simulador bloquea el loop: se descartan los frames acumulados y se
        # reinicia el cooldown desde el fin real de la ejecución.
        self.camera.flush(self.config.flush_frames)
        self.gate.mark_execution_finished(time.monotonic())
