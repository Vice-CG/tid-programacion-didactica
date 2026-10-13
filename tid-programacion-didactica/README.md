# TID: Programación Didáctica

> Aprende lógica de programación **sin pantallas**: ordena bloques físicos sobre una mesa, una cámara los lee y el sistema ejecuta tu programa.

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![OpenCV](https://img.shields.io/badge/OpenCV-ArUco-green)
![Plataforma](https://img.shields.io/badge/Windows%20%7C%20Raspberry%20Pi%205-lightgrey)
![Estado](https://img.shields.io/badge/estado-prototipo-orange)

Proyecto universitario (Capstone / Taller de Investigación). **TID** es una interfaz de programación tangible: cada tarjeta lleva un marcador ArUco que representa una instrucción de Python. Al colocarlas de izquierda a derecha y agregar la ficha **PLAY**, el sistema traduce la secuencia a comandos lógicos y la ejecuta visualmente.

## Cómo funciona

```
 Cámara ──► Detector ArUco ──► Orden espacial ──► Compuerta PLAY ──► Salida
 (USB/CSI)   (DICT_4X4_50)     (centroide X,      (cooldown 5 s,     (simulador 2D
                                izq → der)         anti-rebote)       hoy; LEDs en Pi 5)
```

1. La cámara observa la mesa de forma pasiva.
2. Se detectan los marcadores y se ordenan por el centroide X (izquierda → derecha).
3. Si aparece la ficha **PLAY (0)**, se ejecuta la secuencia (sin PLAY).
4. Tras ejecutar, la pantalla se bloquea y exige **retirar PLAY** (y esperar el cooldown) para evitar lecturas fantasma o bucles.

### Bloques (diccionario `DICT_4X4_50`)

| ID | Bloque | Sintaxis Python | Tipo |
|----|--------|-----------------|------|
| 0 | PLAY | — | Control |
| 1 | Avanzar | `avanzar()` | Movimiento |
| 2 | Girar derecha | `girar_derecha()` | Movimiento |
| 3 | Girar izquierda | `girar_izquierda()` | Movimiento |
| 4 | Si hay obstáculo | `if obstaculo:` | Lógica |
| 5 | Si no | `else:` | Lógica |
| 6 | Mientras | `while True:` | Lógica |
| 7 | Romper | `break` | Lógica |

Los IDs 8–49 del diccionario quedan libres para futuras extensiones (números, variables, etc.).

## Stack y hardware

| | Prototipado (hoy) | Producción (objetivo) |
|---|---|---|
| Equipo | PC con Windows | Raspberry Pi 5 (Raspberry Pi OS, X11) |
| Cámara | Webcam USB Logitech | Webcam USB |
| Backend de captura | `cv2.CAP_DSHOW` | `cv2.CAP_V4L2` |
| Salida | Simulador 2D (OpenCV) | Matriz de LEDs por GPIO |

El backend de captura se elige automáticamente según el sistema operativo (`src/tid/config.py`).

Software: Python 3, OpenCV (`cv2.aruco`), NumPy.

## Instalación

```bash
git clone <URL-DEL-REPOSITORIO>
cd tid-programacion-didactica

python -m venv .venv
# Windows:      .venv\Scripts\activate
# Linux / Pi:   source .venv/bin/activate

pip install -r requirements.txt
pip install -e .          # instala el paquete `tid` en modo editable
```

**Raspberry Pi 5:** si `pip install opencv-python` da problemas, usa el paquete del sistema:

```bash
sudo apt install python3-opencv
python3 -m venv --system-site-packages .venv
```

## Uso

```bash
python -m tid                 # o simplemente: tid
python -m tid --camera 1      # elegir otra cámara (en el prototipo Windows se usó el índice 1)
python -m tid --cooldown 3    # cambiar el bloqueo post-ejecución
```

Pon las fichas en la mesa de izquierda a derecha y cierra con **PLAY**. Presiona **Q** para salir.

### Imprimir las fichas

```bash
cd assets/plantillas
python ../../tools/generador_plantillas.py
```

Genera hojas A4 con 49 marcadores (IDs 0–48) listos para recortar, en versión ArUco y AprilTag.

### Benchmark ArUco vs AprilTags

```bash
python tools/benchmark_aruco_vs_apriltag.py   # [1] ArUco  [2] AprilTags  [Q] salir
```

Compara FPS y latencia de detección en vivo con la cámara.

## Arquitectura del repositorio

```
tid-programacion-didactica/
├── src/tid/
│   ├── __main__.py        # CLI (python -m tid)
│   ├── app.py             # TangibleApp: orquesta el loop principal
│   ├── config.py          # configuración y backend por plataforma
│   ├── core/              # lógica pura, SIN OpenCV (fácil de testear)
│   │   ├── blocks.py      #   catálogo ID ↔ sintaxis Python
│   │   ├── models.py      #   DetectedMarker
│   │   ├── sequence.py    #   orden espacial izquierda → derecha
│   │   ├── state_machine.py#  PLAY + cooldown (ExecutionGate)
│   │   └── parser.py      #   parser con indentación → AST → Python (experimental)
│   ├── vision/            # todo lo que toca la cámara
│   │   ├── camera.py      #   VideoCapture + backend por plataforma
│   │   ├── detector.py    #   ArUco (compatible OpenCV < 4.7 y ≥ 4.7)
│   │   └── overlay.py     #   dibujo sobre el frame
│   └── output/            # backends de salida intercambiables
│       ├── base.py        #   interfaz OutputBackend
│       ├── simulator.py   #   simulador 2D (hoy)
│       └── led_grid.py    #   matriz de LEDs en Pi 5 (pendiente)
├── tests/                 # pytest
├── tools/                 # generador de fichas y benchmark
├── assets/plantillas/     # hojas A4 de marcadores
├── legacy/                # prototipo monolítico original (referencia histórica)
└── docs/                  # decisiones de diseño
```

Principio de diseño: **`core` no importa OpenCV**. La visión entrega `DetectedMarker`; la lógica los ordena, decide cuándo ejecutar y qué significan; la salida los materializa. Cambiar de simulador a LEDs es implementar un `OutputBackend`, sin tocar visión ni lógica. Detalle en [`docs/arquitectura.md`](docs/arquitectura.md).

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

Cubren orden espacial, máquina de estados (PLAY/cooldown), parser y detección real de marcadores generados con OpenCV.

## Roadmap

- [x] Detección ArUco (`DICT_4X4_50`) y orden espacial izquierda → derecha
- [x] Ejecución disparada por PLAY con cooldown y bloqueo visual
- [x] Simulador gráfico 2D del recorrido
- [x] Compatibilidad Windows / Linux y distintas versiones de OpenCV
- [x] Benchmark ArUco vs AprilTags
- [x] Refactor modular del motor (`vision` / `core` / `output`)
- [ ] **Parser con indentación espacial** — AST y análisis por líneas listos; falta la capa de layout (mesa → líneas con indentación). Ver [`docs/parser-indentacion.md`](docs/parser-indentacion.md)
- [ ] **Intérprete** que ejecute el AST (`if obstaculo`, `while True`, `break`) con límite de pasos
- [ ] **Salida a matriz de LEDs** (GPIO) en Raspberry Pi 5
- [ ] Robustez: filtro de estabilidad por N frames, calibración de iluminación
- [ ] Evaluación con usuarios

## Contexto académico

Proyecto de Capstone / Taller de Investigación. _Completar: universidad, carrera, profesor guía, integrantes._

## Licencia

_Por definir._
