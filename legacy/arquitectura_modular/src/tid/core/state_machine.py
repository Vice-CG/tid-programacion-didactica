"""Control de flujo de ejecución: disparo por PLAY + bloqueo con cooldown.

Estados:
    IDLE      -> lectura pasiva de la mesa.
    COOLDOWN  -> se ejecutó una secuencia; se bloquean nuevas lecturas hasta que
                 pasen ``cooldown`` segundos Y la ficha PLAY haya sido retirada.

El tiempo se inyecta (parámetro ``now``) para poder testear sin esperas reales.
"""

from __future__ import annotations

from typing import Optional, Sequence

from .blocks import Block


class ExecutionGate:
    def __init__(self, cooldown: float = 5.0) -> None:
        self.cooldown = cooldown
        self._locked = False
        self._locked_at = 0.0

    @property
    def locked(self) -> bool:
        return self._locked

    def seconds_remaining(self, now: float) -> int:
        """Segundos enteros que faltan de cooldown (0 si ya pasó o no está bloqueado)."""
        if not self._locked:
            return 0
        return max(0, int(self.cooldown - (now - self._locked_at)))

    def update(self, ids: Sequence[int], now: float) -> Optional[list[int]]:
        """Procesa la secuencia leída en el frame actual.

        Returns:
            Lista de comandos (IDs sin PLAY) si debe ejecutarse ahora — puede estar
            vacía si solo había PLAY. ``None`` si no hay que ejecutar nada.
        """
        play_present = Block.PLAY in ids

        if not self._locked:
            if play_present:
                self._locked = True
                self._locked_at = now
                return [i for i in ids if i != Block.PLAY]
            return None

        # Bloqueado: se libera solo si pasó el cooldown y PLAY ya no está en la mesa.
        if (now - self._locked_at) >= self.cooldown and not play_present:
            self._locked = False
        return None

    def mark_execution_finished(self, now: float) -> None:
        """Reinicia el cooldown al terminar la salida (el simulador bloquea el loop)."""
        self._locked_at = now
