"""Punto de entrada: ``python -m tid`` o el comando ``tid``."""

from __future__ import annotations

import argparse
import sys

from .app import TangibleApp
from .config import AppConfig, CameraConfig
from .output.led_grid import LedGridOutput
from .output.simulator import GridSimulator
from .vision.camera import CameraError


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="tid", description="TID: Programación Didáctica")
    p.add_argument("--camera", type=int, default=0, help="índice de la cámara (default: 0)")
    p.add_argument("--width", type=int, default=640)
    p.add_argument("--height", type=int, default=480)
    p.add_argument("--output", choices=["sim", "led"], default="sim",
                   help="salida: simulador gráfico (sim) o matriz de LEDs (led)")
    p.add_argument("--cooldown", type=float, default=5.0, help="segundos de bloqueo tras ejecutar")
    args = p.parse_args(argv)

    config = AppConfig(
        camera=CameraConfig(index=args.camera, width=args.width, height=args.height),
        cooldown_s=args.cooldown,
    )
    output = GridSimulator() if args.output == "sim" else LedGridOutput()

    try:
        TangibleApp(config, output).run()
    except CameraError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
