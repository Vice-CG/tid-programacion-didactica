> **⚠️ Documento histórico — diseño NO implementado.**
> Describe una propuesta de trabajo futuro (bloques `if` / `else` / `while` / `break` con indentación espacial) para la arquitectura modular archivada en esta carpeta. El sistema final (`control_matriz.py`) **no** implementa condicionales, bucles ni indentación, y reutiliza los IDs 5 y 6 con otro significado (5 = Modo Debug, 6 = Breakpoint).

# Parser con indentación espacial

## Estado actual

`core/parser.py` ya implementa, con tests:

- AST: `Command`, `If` (con `else`), `While`, `Break`.
- `parse_lines(list[Line(indent, block)])`: construye el AST con una pila de niveles de indentación y valida errores de sintaxis (`else` sin `if`, `break` fuera de `while`, cuerpos vacíos, indentación inconsistente, `PLAY` dentro del programa).
- `to_python(ast)`: genera el código Python legible.

**Lo que falta** es la capa de *layout*: convertir los marcadores detectados en la mesa en esa lista de `Line(indent, block)`.

## Decisión de diseño abierta: ¿cómo se expresa la indentación en la mesa?

Hoy el sistema lee **una sola fila** de izquierda a derecha, y eso no permite anidar. Opciones:

### A. Varias filas (estilo código fuente)
Cada fila es una línea, de arriba hacia abajo; la indentación se mide por el desplazamiento en X del primer bloque de la fila.

- Agrupar marcadores en filas por clustering de `center_y` (tolerancia ≈ medio alto de ficha).
- `indent = round((x_primer_bloque − x_referencia) / ancho_de_indentación)`.
- ✅ Es la analogía más directa con Python y es muy didáctica.
- ⚠️ Exige una mesa más grande o una grilla impresa, y es sensible a ángulo y distorsión de cámara.

### B. Fila única con fichas de indentación
Se añade un bloque "tab" (ID ≥ 8) que sube/baja el nivel dentro de la misma fila.

- ✅ Mantiene el orden izquierda → derecha que ya funciona.
- ⚠️ Menos legible: la indentación pasa a ser una ficha más, no una posición.

### C. Guías físicas
Mesa con carriles o líneas impresas; la fila se asigna por carril.

- ✅ Muy robusto frente al ruido de posición.
- ⚠️ Requiere fabricar el tablero.

**Recomendación:** prototipar A sobre una grilla impresa (reutiliza el trabajo de detección actual) y comparar con B en una prueba corta con usuarios.

## Plan de implementación

1. `core/layout.py`: `markers_to_lines(markers, *, row_tol, indent_width) -> list[Line]` (función pura, testeable con marcadores sintéticos).
2. Conectar `layout → parse_lines → to_python` en `TangibleApp`; mostrar el código generado y los `ParseError` en pantalla (con mensajes pensados para estudiantes).
3. `core/interpreter.py`: ejecutar el AST sobre una interfaz `Robot` (`avanzar`, `girar_*`, `hay_obstaculo`) con un tope de pasos para que `while True` sin `break` no cuelgue el sistema.
4. Hacer que simulador y LEDs consuman esa misma interfaz `Robot`.

## Preguntas abiertas para el equipo

- ¿De dónde sale `obstaculo` en el simulador? (celdas bloqueadas en el mapa, un bloque físico extra, aleatorio...)
- ¿PLAY debe estar siempre al final de la secuencia o puede ir en cualquier posición? Hoy se acepta en cualquier posición y se descarta del programa.
