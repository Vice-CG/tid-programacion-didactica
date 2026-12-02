# TID: Programación Didáctica

> Interfaz física para que niños aprendan lógica de programación **sin pantallas**: ordenan fichas impresas sobre la mesa, una cámara las lee y el programa se ejecuta en la matriz LED de un Sense HAT.

![Python](https://img.shields.io/badge/Python-3-blue)
![OpenCV](https://img.shields.io/badge/OpenCV-ArUco%204x4__50-green)
![Hardware](https://img.shields.io/badge/Raspberry%20Pi%205-Sense%20HAT%20v2-c51a4a)

Proyecto del curso **ING300: Taller de Investigación Dirigida I**, Universidad Adolfo Ibáñez (UAI).

## Cómo funciona

1. El niño arma un programa con **fichas ArUco** (Avanzar, Girar derecha, Girar izquierda). Puede usar una o varias filas, que se leen de izquierda a derecha y de arriba abajo, igual que un texto.
2. Una webcam sobre la mesa detecta las fichas. El sistema las recuerda medio segundo, para que un parpadeo de la cámara no cambie el programa, y las ordena aunque las filas estén algo inclinadas.
3. Con el **joystick del Sense HAT** se elige el nivel y se da *Play*. El personaje (LED azul) recorre el sendero en la matriz 8x8 hasta la meta (LED verde).
4. Al ganar, la consola muestra el mismo programa escrito en **Python** (`move_forward()`, `turn_right()`, `turn_left()`).
5. Con la ficha **Modo Debug** y fichas de **Breakpoint**, el niño puede pausar, cambiar la velocidad y avanzar o retroceder paso a paso para encontrar su error.

### Fichas (`DICT_4X4_50`)

| ID | Ficha | Python | Uso |
|---|---|---|---|
| 1 | Avanzar | `move_forward()` | Movimiento |
| 2 | Girar derecha | `turn_right()` | Movimiento |
| 3 | Girar izquierda | `turn_left()` | Movimiento |
| 5 | Modo Debug | — | Se pone en cualquier parte de la mesa a la vista de la cámara y activa el modo depuración |
| 6 | Breakpoint | — | Se intercala entre movimientos: pausa en Modo Debug y se ignora en Modo Normal |

Hay **3 niveles** adaptados de Blockly Maze, con su numeración original: **1, 2 y 4**. El Nivel 4 es una escalera de 4 peldaños que se resuelve con 15 fichas, pensada para practicar la lectura en varias filas y el Modo Debug.

## Hardware

- Raspberry Pi 5 con Raspberry Pi OS (sesión **X11**)
- Raspberry Pi Sense HAT v2 (matriz LED RGB 8x8 + joystick)
- Webcam USB (validado con Logitech 720p)
- Monitor para la ventana de apoyo, fichas impresas y buena iluminación sobre la mesa

## Inicio rápido

En la Raspberry Pi:

```bash
sudo apt install python3-sense-hat python3-rtimulib
git clone https://github.com/Vice-CG/tid-programacion-didactica.git
cd tid-programacion-didactica
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 control_matriz.py
```

Los pasos completos están en el **[Manual de Usuario](docs/manual_usuario.md)**: instalación, cambio a X11, impresión de las fichas, controles del joystick, ejemplos y solución de problemas.

## Estructura del repositorio

```
.
├── control_matriz.py      # Programa principal (Raspberry Pi 5 + Sense HAT v2)
├── requirements.txt       # OpenCV ≥ 4.7 y NumPy (el Sense HAT se instala con apt)
├── assets/plantillas/     # Hojas A4 listas para imprimir (PNG, 300 DPI)
├── docs/
│   ├── manual_usuario.md  # Montaje, instalación y uso paso a paso
│   └── arquitectura.md    # Diseño interno: visión, lectura multilínea, FSM, salida LED
├── tools/                 # Generadores de plantillas y benchmark ArUco vs AprilTags
└── legacy/                # Etapas anteriores del proyecto (referencia histórica)
```

### Plantillas para imprimir (`assets/plantillas/`)

| Archivo | Contenido |
|---|---|
| `Plantilla_Movimientos_A4.png` | 49 fichas de movimiento (IDs 1, 2 y 3 repetidos, con su nombre) |
| `Plantilla_Mini_ARUCO_A4.png` | ArUco IDs 0–48, de ~1,7 cm (de aquí se recortan las fichas 5 y 6) |
| `Plantilla_ARUCO_A4.png` | ArUco IDs 0–19 en tamaño grande |
| `Plantilla_Mini_APRILTAGS_A4.png` / `Plantilla_APRILTAGS_A4.png` | AprilTags `36h11`, solo para el benchmark |

### Herramientas (`tools/`)

- `generador_movimientos.py`: regenera `Plantilla_Movimientos_A4.png`.
- `generador.py`: regenera las plantillas Mini de ArUco y AprilTags.
- `benchmark.py`: compara en vivo los FPS y la latencia de ArUco `4x4_50` y AprilTags `36h11`, con filtro paso bajo. Teclas `1`/`2` para cambiar y `Q` para salir.

### Historial (`legacy/`)

Contiene el simulador 2D original en Windows y la arquitectura modular basada en una ficha PLAY, que se reemplazaron por la versión final. Ver [`legacy/README.md`](legacy/README.md).

## Alcance

El sistema implementa **secuencias de movimientos** (en una o varias filas), **Modo Debug** y **Breakpoints**. No implementa bucles, condicionales ni reconocimiento de texto. La propuesta de bloques `if`/`while` con indentación quedó como trabajo futuro, en [`legacy/arquitectura_modular/parser-indentacion.md`](legacy/arquitectura_modular/parser-indentacion.md).
