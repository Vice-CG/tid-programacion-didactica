"""Contrato común de los backends de salida."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Sequence


class OutputBackend(ABC):
    """Recibe la lista de IDs de comandos (sin PLAY) y los materializa."""

    @abstractmethod
    def run(self, commands: Sequence[int]) -> None:
        """Ejecuta la secuencia. Puede bloquear hasta terminar."""

    def close(self) -> None:
        """Libera recursos (ventanas, GPIO...). Opcional."""
