# Arquitectura del sistema final

Todo el sistema está en un solo archivo, [`control_matriz.py`](../control_matriz.py). Se validó en **Raspberry Pi 5 + Sense HAT v2 + webcam USB Logitech 720p**. El programa es un ciclo principal no bloqueante que reúne:

- la visión por computadora,
- la interpretación de las fichas,
- una máquina de estados finita (FSM),
- y la salida a la matriz LED.

```mermaid
flowchart LR
    CAM["Webcam USB<br/>V4L2 + MJPG"] --> DET["Detector ArUco<br/>DICT_4X4_50"]
    DET --> MEM["actualizar_memoria_fichas<br/>(persistencia TTL 0,5 s)"]
    MEM --> ORD["ordenar_multilinea<br/>(filas de izq. a der., de arriba abajo)"]
    ORD --> COMP["compilar_secuencia<br/>(lista de pasos precalculada)"]
    JOY["Joystick Sense HAT"] --> FSM["FSM<br/>ESPERANDO / EJECUTANDO / PAUSADO"]
    COMP --> FSM
    FSM --> LED["Matriz LED 8x8<br/>Sense HAT"]
    FSM --> WIN["Ventana OpenCV<br/>(frame congelado + HUD)"]
    FSM --> CON["Consola<br/>(traducción a Python)"]
```

## 1. Captura (`inicializar_camara`)

- Prueba los índices de cámara 0 y 1 con el backend **`cv2.CAP_V4L2`**.
- Configura **MJPG** antes de la resolución, y luego **1280x720 a 30 FPS** con `CAP_PROP_BUFFERSIZE = 1`, para trabajar siempre con el frame más reciente.
- Si no logra leer un frame en 720p, **baja automáticamente a 640x480**. Si tampoco funciona, termina con un mensaje de error.

## 2. Detección (`crear_detector_aruco`)

- Diccionario **`DICT_4X4_50`**. El detector se crea una sola vez y es compatible con la API de OpenCV ≥ 4.7 (`ArucoDetector`) y con la anterior.
- Parámetros ajustados para fichas pequeñas y sombras:
  - `minMarkerPerimeterRate = 0.015`
  - umbral adaptativo con ventanas de 3 a 23 px, en pasos de 4
  - refinamiento de esquinas `CORNER_REFINE_SUBPIX`
- La cámara solo se lee en el estado `ESPERANDO`.

## 3. Persistencia espacial (`actualizar_memoria_fichas`)

Cada ficha válida (IDs 1, 2, 3, 5 y 6) se guarda con su centro, su tamaño, sus esquinas y la hora en que se vio por última vez. En cada frame, cada detección se asocia a la ficha guardada **más cercana con el mismo ID**, si está a menos de 0,65 veces su lado. Una ficha solo se olvida cuando lleva más de **`TTL_MEMORIA = 0,50 s`** sin verse. Así se eliminan los parpadeos de 1 o 2 frames que antes cambiaban la secuencia.

## 4. Lectura multilínea (`ordenar_multilinea`)

- El **ID 5 (Modo Debug)** no forma parte del programa. Si aparece en cualquier parte de la imagen, activa el Modo Debug.
- Con las demás fichas (1, 2, 3 y 6) se arman filas por **encadenamiento de vecinos**:
  1. La semilla es la ficha que está más arriba en la imagen.
  2. Desde ella se buscan vecinos **hacia la izquierda** y luego **hacia la derecha**. Cada vecino debe estar a una diferencia vertical de, como mucho, 0,85 veces el lado promedio de una ficha.
  3. Como la comparación se hace con la última ficha agregada, la fila puede estar **inclinada** (armada a mano), siempre que no haya saltos bruscos entre fichas vecinas.
  4. Cuando la fila se acaba, se agrega a la secuencia y se repite el proceso con las fichas restantes. Así se lee la fila de más abajo.

## 5. Compilación (`compilar_secuencia`)

La secuencia de IDs se convierte en una **lista de estados precalculados** (`x`, `y`, `dx`, `dy`, comando). Esto permite avanzar y **retroceder** paso a paso sin recalcular nada.

| ID | Efecto | Python mostrado en consola |
|---|---|---|
| 1 | Avanza una casilla en la dirección actual | `move_forward()` |
| 2 | Gira 90° a la derecha | `turn_right()` |
| 3 | Gira 90° a la izquierda | `turn_left()` |
| 6 | Breakpoint: marca una pausa después del paso anterior (solo en Modo Debug; en Modo Normal se ignora) | `# --- BREAKPOINT ---` |

El jugador parte de la casilla de inicio del nivel, mirando a la derecha. **Solo se evalúa la posición final**: si coincide con la meta es victoria y, si no, es error. Los movimientos intermedios fuera del sendero no se marcan como error.

## 6. Máquina de estados (FSM)

```mermaid
stateDiagram-v2
    [*] --> ESPERANDO
    ESPERANDO --> EJECUTANDO: Click (hay ≥1 ficha de movimiento)
    ESPERANDO --> PAUSADO: Click en Debug con Breakpoint antes del paso 1
    EJECUTANDO --> PAUSADO: Click · Arriba (Debug) · Breakpoint
    PAUSADO --> EJECUTANDO: Click (Resume)
    EJECUTANDO --> ESPERANDO: Abajo (Stop) · fin de la secuencia
    PAUSADO --> ESPERANDO: Abajo (Stop) · Step → en el último paso (Debug)
```

- **No bloqueante.** El ciclo principal lee la cámara (solo en `ESPERANDO`), procesa los eventos del joystick (`sense.stick.get_events()`), avanza un paso cuando se cumple el tiempo de la velocidad elegida y redibuja. El jugador parpadea cada 0,25 s. Las únicas esperas bloqueantes son la animación de victoria (2 s) y la pantalla roja de error (1,2 s).
- **Velocidades** (`VELOCIDADES`): x0.5 = 1,6 s, x1.0 = 0,8 s, x2.0 = 0,4 s por paso. El Modo Normal siempre usa x1.0. En Modo Debug, la velocidad elegida se mantiene entre ejecuciones.
- **Frame congelado.** Al dar Play se guarda la imagen con las fichas numeradas (`frame_congelado`). Durante la ejecución, la ficha en curso aparece resaltada sobre esa imagen.
- **Fin de ejecución.**
  - Si gana: check blanco y resumen en consola con el código Python. Luego pasa al **siguiente nivel** del ciclo 1 → 2 → 4 → 1.
  - Si no llega a la meta: pantalla roja y se reinicia el **mismo** nivel.
  - En ambos casos se vacía el buffer de la cámara, se borran la memoria de fichas y los eventos pendientes del joystick, y se vuelve a `ESPERANDO`.

## 7. Salida en el Sense HAT (`dibujar_matriz`)

Se usa `sense.low_light = True`.

| Color | Significado |
|---|---|
| Gris tenue | Sendero del nivel |
| Azul parpadeante | Jugador |
| Amarillo parpadeante | Jugador en pausa |
| Verde | Meta |
| Check blanco | Victoria |
| Rojo completo | Error (no llegó a la meta) |

## 8. Niveles

Son adaptaciones de **Blockly Maze** y conservan su numeración.

| Nivel | Inicio → Meta (x, y) | Solución mínima |
|---|---|---|
| 1 | (2,4) → (4,4) | 2 fichas: Avanzar, Avanzar |
| 2 | (2,4) → (4,3) | 5 fichas: Avanzar, Izquierda, Avanzar, Derecha, Avanzar |
| 4 | (1,6) → (5,2) | 15 fichas: escalera de 4 peldaños, sin bucles |

## Decisiones de diseño

- **Un solo archivo.** Se priorizó un script fácil de copiar y ejecutar en la Raspberry Pi, por sobre la arquitectura modular anterior (archivada en [`legacy/`](../legacy/README.md)).
- **Joystick en vez de ficha PLAY.** Elimina las lecturas fantasma y el cooldown de la etapa anterior: la ejecución empieza solo con una acción explícita.
- **Cámara congelada durante la ejecución.** Si un niño mueve fichas mientras corre el programa, la ejecución no cambia.
- **ArUco en vez de AprilTags.** La comparación se hizo con [`tools/benchmark.py`](../tools/benchmark.py), que mide FPS y latencia en vivo de `DICT_4X4_50` contra `DICT_APRILTAG_36h11`, con un filtro paso bajo (90 % historial / 10 % valor actual) para mostrar métricas estables.
