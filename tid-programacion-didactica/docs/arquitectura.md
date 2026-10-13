# Arquitectura

## Capas y dependencias

```mermaid
flowchart LR
    subgraph vision [vision/ — usa OpenCV]
        CAM[Camera] --> DET[MarkerDetector]
    end
    subgraph core [core/ — Python puro + NumPy]
        SEQ[order_left_to_right] --> GATE[ExecutionGate]
        PARSER[parser: Line → AST → Python]
    end
    subgraph output [output/]
        SIM[GridSimulator]
        LED[LedGridOutput]
    end
    DET -- DetectedMarker --> SEQ
    GATE -- comandos --> SIM
    GATE -. futuro .-> PARSER
    PARSER -. futuro .-> SIM
    PARSER -. futuro .-> LED
    APP[TangibleApp] --- CAM
    APP --- GATE
    APP --- SIM
```

Regla de dependencias: `core` no importa `vision` ni `output`; `vision` y `output` dependen de `core` (por los tipos y el catálogo de bloques). Solo `app.py` conoce a todos.

## Responsabilidades

| Módulo | Responsabilidad | Depende de OpenCV |
|---|---|---|
| `vision/camera.py` | Abrir cámara, backend por plataforma, vaciar buffer | Sí |
| `vision/detector.py` | Detectar ArUco → `list[DetectedMarker]` | Sí |
| `vision/overlay.py` | Dibujar marcadores, estado y pantalla de bloqueo | Sí |
| `core/sequence.py` | Ordenar por centroide X | No |
| `core/state_machine.py` | Cuándo ejecutar (PLAY) y cuándo desbloquear (cooldown + ficha retirada) | No |
| `core/blocks.py` | Catálogo ID ↔ Python | No |
| `core/parser.py` | Líneas indentadas → AST → código Python | No |
| `output/*` | Materializar la secuencia (simulador, LEDs) | Solo el simulador |

## Decisiones

- **Tiempo inyectado en `ExecutionGate`**: `update(ids, now)` recibe el reloj por parámetro, así el cooldown se testea sin `sleep`.
- **`mark_execution_finished`**: el simulador bloquea el loop (`cv2.waitKey`), por lo que el cooldown debe contarse desde el *fin* de la ejecución, no desde su inicio. Tras ejecutar también se descartan frames del buffer de la cámara.
- **Detector creado una vez**: el prototipo instanciaba `ArucoDetector` en cada frame.
- **`np.ravel(ids)`** al leer los IDs: evita diferencias de forma del array entre versiones y plataformas de OpenCV.
- **Backend de captura por plataforma** (`CAP_DSHOW` en Windows, `CAP_V4L2` en Linux), con *fallback* al backend automático.
- **Salidas intercambiables** vía `OutputBackend`; el simulador y los LEDs deberían compartir un mismo intérprete para tener idéntica semántica.

## Pendiente relevante

- El simulador **bloquea** el hilo principal mientras anima. Si más adelante se necesita seguir leyendo la cámara durante la ejecución (p. ej. detener con un gesto), habrá que mover la salida a un hilo o convertirla en no bloqueante.
- Con LEDs por GPIO conviene que `run()` sea cancelable.
