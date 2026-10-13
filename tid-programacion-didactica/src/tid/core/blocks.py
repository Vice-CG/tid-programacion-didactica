"""Catálogo de bloques: mapeo ID de marcador ArUco (DICT_4X4_50) -> sintaxis Python."""

from __future__ import annotations

from enum import IntEnum


class Block(IntEnum):
    PLAY = 0
    AVANZAR = 1
    GIRAR_DERECHA = 2
    GIRAR_IZQUIERDA = 3
    IF_OBSTACULO = 4
    ELSE = 5
    WHILE_TRUE = 6
    BREAK = 7


PYTHON_SYNTAX: dict[Block, str] = {
    Block.PLAY: "PLAY",
    Block.AVANZAR: "avanzar()",
    Block.GIRAR_DERECHA: "girar_derecha()",
    Block.GIRAR_IZQUIERDA: "girar_izquierda()",
    Block.IF_OBSTACULO: "if obstaculo:",
    Block.ELSE: "else:",
    Block.WHILE_TRUE: "while True:",
    Block.BREAK: "break",
}

MOTION_BLOCKS = frozenset({Block.AVANZAR, Block.GIRAR_DERECHA, Block.GIRAR_IZQUIERDA})
LOGIC_BLOCKS = frozenset({Block.IF_OBSTACULO, Block.ELSE, Block.WHILE_TRUE, Block.BREAK})
# Bloques que terminan en ":" y abren un cuerpo indentado.
HEADER_BLOCKS = frozenset({Block.IF_OBSTACULO, Block.ELSE, Block.WHILE_TRUE})


def describe(marker_id: int) -> str:
    """Sintaxis Python de un ID; texto de aviso si el ID no está en el catálogo."""
    try:
        return PYTHON_SYNTAX[Block(marker_id)]
    except ValueError:
        return f"ID_{marker_id}_DESCONOCIDO"
