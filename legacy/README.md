# Legacy: etapas anteriores del proyecto

Esta carpeta guarda versiones anteriores como **referencia histórica**. Nada de esto se usa en el sistema final y no hace falta para ejecutarlo. El sistema final es [`control_matriz.py`](../control_matriz.py), en la raíz del repositorio.

## Etapa 1: Simulador gráfico 2D en Windows (`simulador.py`)

Es el primer prototipo funcional, en un solo archivo.

- Abre la webcam con **DirectShow** (`cv2.CAP_DSHOW`, índice 1), en 640x480 con MJPG.
- Detecta marcadores ArUco `DICT_4X4_50` y los ordena **en una sola fila**, de izquierda a derecha.
- El programa se ejecuta al poner una ficha **PLAY (ID 0)**.
- Muestra el recorrido en una ventana OpenCV de 500x500 px que hace de simulador 2D.
- Después de cada ejecución **vacía el buffer de la cámara** y aplica una **pausa didáctica de 5 s**, y no vuelve a leer la mesa hasta que se retire la ficha PLAY. Así evita lecturas fantasma y que el programa se vuelva a ejecutar solo.

Dejó de usarse cuando el destino pasó a ser la Raspberry Pi 5 con salida física al Sense HAT.

## Etapa 2: Arquitectura modular (`arquitectura_modular/`)

Fue un refactor del prototipo en un paquete Python (`src/tid/`) separado en capas `vision/`, `core/` y `output/`, con tests en pytest.

| Ruta | Contenido |
|---|---|
| `src/tid/` | Paquete `tid` con CLI (`python -m tid`), compuerta PLAY + cooldown (`ExecutionGate`), orden en una sola fila y un parser experimental con indentación |
| `tests/` | Tests de esa arquitectura (orden, máquina de estados PLAY, parser, detector) |
| `pyproject.toml` | Instalación del paquete `tid` |
| `parser-indentacion.md` | Propuesta de diseño (**no implementada**) para bloques `if` / `else` / `while` / `break` |

Por qué se archivó:

- **Usa otros IDs.** Ahí el ID 0 es PLAY, el 5 es `else` y el 6 es `while True`. En el sistema final, el 5 es Modo Debug, el 6 es Breakpoint y el ID 0 no se usa.
- **La salida a LEDs nunca se implementó.** `output/led_grid.py` lanza `NotImplementedError`.
- **La versión final cambió de enfoque.** Se juega con el joystick del Sense HAT en vez de la ficha PLAY y lee varias filas de fichas. Todo eso se programó directamente en `control_matriz.py`.

Los tests de esta carpeta prueban el paquete `tid` archivado, no el sistema final. Para correrlos hay que estar dentro de `arquitectura_modular/` e instalar `pytest`.

## Etapa 3 (final): Raspberry Pi 5 + Sense HAT v2

Ver [`../README.md`](../README.md), [`../docs/arquitectura.md`](../docs/arquitectura.md) y [`../docs/manual_usuario.md`](../docs/manual_usuario.md).
