"""Parser experimental: líneas indentadas de bloques -> AST -> código Python.

Entrada: ``Line(indent, block)``, una instrucción por línea. Cómo se obtienen esas
líneas desde la mesa (agrupar por Y, medir indentación por X) es una capa de layout
separada, todavía pendiente: ver ``docs/parser-indentacion.md``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Sequence, Union

from .blocks import PYTHON_SYNTAX, Block

# ---------------------------------------------------------------- AST ----


@dataclass
class Command:
    block: Block


@dataclass
class Break:
    pass


@dataclass
class While:
    body: list["Node"] = field(default_factory=list)


@dataclass
class If:
    body: list["Node"] = field(default_factory=list)
    orelse: list["Node"] = field(default_factory=list)
    has_else: bool = False


Node = Union[Command, Break, While, If]


class ParseError(ValueError):
    """Error de sintaxis en la secuencia de bloques (mensaje apto para el usuario)."""


@dataclass(frozen=True)
class Line:
    indent: int
    block: Block


# ------------------------------------------------------------- parser ----


def parse_lines(lines: Sequence[Line]) -> list[Node]:
    root: list[Node] = []
    # Pila de (indent_del_encabezado, cuerpo, tipo). La raíz tiene indent -1.
    stack: list[tuple[int, list[Node], str]] = [(-1, root, "root")]

    for n, line in enumerate(lines, start=1):
        if line.block == Block.PLAY:
            raise ParseError(f"Línea {n}: PLAY no puede formar parte del programa.")

        # Cierra los cuerpos cuya indentación ya terminó.
        while len(stack) > 1 and stack[-1][0] >= line.indent:
            stack.pop()

        head_indent, target, _ = stack[-1]
        if line.indent != head_indent + 1:
            raise ParseError(f"Línea {n}: indentación inesperada ({line.indent}).")

        if line.block == Block.ELSE:
            prev = target[-1] if target else None
            if not isinstance(prev, If) or prev.has_else:
                raise ParseError(f"Línea {n}: 'else' sin un 'if' previo al mismo nivel.")
            prev.has_else = True
            stack.append((line.indent, prev.orelse, "else"))
        elif line.block == Block.IF_OBSTACULO:
            node = If()
            target.append(node)
            stack.append((line.indent, node.body, "if"))
        elif line.block == Block.WHILE_TRUE:
            node = While()
            target.append(node)
            stack.append((line.indent, node.body, "while"))
        elif line.block == Block.BREAK:
            if not any(kind == "while" for _, _, kind in stack):
                raise ParseError(f"Línea {n}: 'break' fuera de un ciclo while.")
            target.append(Break())
        else:
            target.append(Command(line.block))

    _check_no_empty_bodies(root)
    return root


def _check_no_empty_bodies(nodes: Sequence[Node]) -> None:
    for node in nodes:
        if isinstance(node, While):
            if not node.body:
                raise ParseError("Un 'while' no tiene instrucciones dentro.")
            _check_no_empty_bodies(node.body)
        elif isinstance(node, If):
            if not node.body:
                raise ParseError("Un 'if' no tiene instrucciones dentro.")
            _check_no_empty_bodies(node.body)
            if node.has_else:
                if not node.orelse:
                    raise ParseError("Un 'else' no tiene instrucciones dentro.")
                _check_no_empty_bodies(node.orelse)


# ----------------------------------------------------------- generador ----


def to_python(program: Sequence[Node], indent: int = 0) -> str:
    """Renderiza el AST como código Python legible (para mostrar al estudiante)."""
    pad = "    " * indent
    out: list[str] = []
    for node in program:
        if isinstance(node, Command):
            out.append(pad + PYTHON_SYNTAX[node.block])
        elif isinstance(node, Break):
            out.append(pad + PYTHON_SYNTAX[Block.BREAK])
        elif isinstance(node, While):
            out.append(pad + PYTHON_SYNTAX[Block.WHILE_TRUE])
            out.append(to_python(node.body, indent + 1))
        elif isinstance(node, If):
            out.append(pad + PYTHON_SYNTAX[Block.IF_OBSTACULO])
            out.append(to_python(node.body, indent + 1))
            if node.has_else:
                out.append(pad + PYTHON_SYNTAX[Block.ELSE])
                out.append(to_python(node.orelse, indent + 1))
    return "\n".join(out)
