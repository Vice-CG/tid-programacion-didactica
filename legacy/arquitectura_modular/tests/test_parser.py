import pytest

from tid.core.blocks import Block
from tid.core.parser import Line, ParseError, parse_lines, to_python

A, GD, GI = Block.AVANZAR, Block.GIRAR_DERECHA, Block.GIRAR_IZQUIERDA
IF, ELSE, WHILE, BRK = Block.IF_OBSTACULO, Block.ELSE, Block.WHILE_TRUE, Block.BREAK


def lines(*items):
    return [Line(i, b) for i, b in items]


def test_flat_program():
    prog = parse_lines(lines((0, A), (0, GD), (0, A)))
    assert to_python(prog) == "avanzar()\ngirar_derecha()\navanzar()"


def test_while_with_nested_if_else_and_break():
    prog = parse_lines(lines(
        (0, WHILE),
        (1, IF), (2, GD),
        (1, ELSE), (2, A),
        (1, BRK),
    ))
    assert to_python(prog) == (
        "while True:\n"
        "    if obstaculo:\n"
        "        girar_derecha()\n"
        "    else:\n"
        "        avanzar()\n"
        "    break"
    )


def test_code_after_block_returns_to_outer_level():
    prog = parse_lines(lines((0, WHILE), (1, A), (1, BRK), (0, GI)))
    assert to_python(prog).splitlines()[-1] == "girar_izquierda()"


def test_else_without_if_fails():
    with pytest.raises(ParseError):
        parse_lines(lines((0, ELSE), (1, A)))


def test_break_outside_loop_fails():
    with pytest.raises(ParseError):
        parse_lines(lines((0, BRK)))


def test_empty_body_fails():
    with pytest.raises(ParseError):
        parse_lines(lines((0, WHILE), (0, A)))


def test_bad_indentation_fails():
    with pytest.raises(ParseError):
        parse_lines(lines((0, A), (1, A)))


def test_play_in_program_fails():
    with pytest.raises(ParseError):
        parse_lines(lines((0, Block.PLAY)))
