import cv2
import numpy as np
import sys
import time
from sense_hat import SenseHat

# --- INICIALIZAR SENSE HAT ---
try:
    sense = SenseHat()
    sense.low_light = True
    sense.clear()
except Exception:
    print("Error al inicializar el Sense HAT. Asegúrate de que esté bien conectado.")
    sys.exit()

# --- COLORES RGB ---
O = [0, 0, 0]        # Apagado
G = [50, 50, 50]     # Sendero
P = [0, 0, 255]      # Jugador (normal / ejecutando)
Y = [255, 200, 0]    # Jugador (pausado en debug)
M = [0, 255, 0]      # Meta
W = [255, 255, 255]  # Check de victoria
R = [255, 0, 0]      # Error

# --- MAPAS DE NIVELES ---
NIVELES = {
    1: {
        "inicio": (2, 4),
        "meta": (4, 4),
        "mapa": [
            [0,0,0,0,0,0,0,0],
            [0,0,0,0,0,0,0,0],
            [0,0,0,0,0,0,0,0],
            [0,0,0,0,0,0,0,0],
            [0,0,1,1,1,0,0,0],
            [0,0,0,0,0,0,0,0],
            [0,0,0,0,0,0,0,0],
            [0,0,0,0,0,0,0,0]
        ]
    },
    2: {
        "inicio": (2, 4),
        "meta": (4, 3),
        "mapa": [
            [0,0,0,0,0,0,0,0],
            [0,0,0,0,0,0,0,0],
            [0,0,0,0,0,0,0,0],
            [0,0,0,1,1,0,0,0],
            [0,0,1,1,0,0,0,0],
            [0,0,0,0,0,0,0,0],
            [0,0,0,0,0,0,0,0],
            [0,0,0,0,0,0,0,0]
        ]
    },
    4: {
        "inicio": (1, 6),
        "meta": (5, 2),
        "mapa": [
            [0,0,0,0,0,0,0,0],
            [0,0,0,0,0,0,0,0],
            [0,0,0,0,0,1,0,0],
            [0,0,0,0,1,1,0,0],
            [0,0,0,1,1,0,0,0],
            [0,0,1,1,0,0,0,0],
            [0,1,1,0,0,0,0,0],
            [0,0,0,0,0,0,0,0]
        ]
    }
}

ORDEN_NIVELES = [1, 2, 4]

# Escala de velocidades: (multiplicador, delay en segundos)
VELOCIDADES = [
    (0.5, 1.6),
    (1.0, 0.8),
    (2.0, 0.4)
]

NOMBRES_CMD = {
    1: "move_forward() # ↑",
    2: "turn_right()   # ↻",
    3: "turn_left()    # ↺",
    6: "# --- BREAKPOINT ---"
}

# Tiempo (segundos) que se mantiene recordada una ficha si parpadea 1-2 frames
TTL_MEMORIA = 0.50

# Variables globales del juego
nivel_actual = 1
jugadorX, jugadorY = 2, 4
metaX, metaY = 4, 4
dirX, dirY = 1, 0

def siguiente_nivel(nivel):
    idx = ORDEN_NIVELES.index(nivel)
    return ORDEN_NIVELES[(idx + 1) % len(ORDEN_NIVELES)]

def anterior_nivel(nivel):
    idx = ORDEN_NIVELES.index(nivel)
    return ORDEN_NIVELES[(idx - 1) % len(ORDEN_NIVELES)]

def cargar_nivel():
    global jugadorX, jugadorY, metaX, metaY, dirX, dirY
    datos = NIVELES[nivel_actual]
    jugadorX, jugadorY = datos["inicio"]
    metaX, metaY = datos["meta"]
    dirX, dirY = 1, 0

def dibujar_matriz(estado_parpadeo, estado_fsm="ESPERANDO"):
    pixels = []
    mapa_actual = NIVELES[nivel_actual]["mapa"]
    color_jugador = Y if estado_fsm == "PAUSADO" else P

    for y in range(8):
        for x in range(8):
            if x == jugadorX and y == jugadorY:
                if estado_parpadeo:
                    pixels.append(M if (x == metaX and y == metaY) else O)
                else:
                    pixels.append(color_jugador)
            elif x == metaX and y == metaY:
                pixels.append(M)
            elif mapa_actual[y][x] == 1:
                pixels.append(G)
            else:
                pixels.append(O)

    sense.set_pixels(pixels)

def mostrar_victoria():
    sense.clear()
    for x, y in [(1, 4), (2, 5), (3, 6), (4, 5), (5, 4), (6, 3)]:
        sense.set_pixel(x, y, W)
    time.sleep(2.0)

def imprimir_resumen(comandos, nivel_superado):
    prox = siguiente_nivel(nivel_superado)
    lineas = len([c for c in comandos if c in (1, 2, 3)])
    print("\n" + "=" * 45)
    print("Congratulations!")
    print(f"You solved level {nivel_superado} with {lineas} lines of Python:")
    for cmd in comandos:
        print(NOMBRES_CMD.get(cmd, f"unknown_command({cmd})"))
    print(f"Are you ready for level {prox}?")
    print("=" * 45 + "\n")

def actualizar_memoria_fichas(memoria, corners, ids, ahora):
    """Mantiene persistencia espacial de marcadores para eliminar parpadeos breves."""
    usados = set()

    if ids is not None:
        for i, id_arr in enumerate(np.ravel(ids)):
            id_val = int(id_arr)
            if id_val not in (1, 2, 3, 5, 6):
                continue

            pts = corners[i][0].astype(np.float32)
            cx = float(np.mean(pts[:, 0]))
            cy = float(np.mean(pts[:, 1]))
            lado = float(np.linalg.norm(pts[0] - pts[1]))

            # Buscar la ficha previa más cercana con el mismo ID
            mejor_idx = None
            mejor_dist = float("inf")
            for idx, m in enumerate(memoria):
                if idx in usados or m["id"] != id_val:
                    continue
                dist = float(np.hypot(cx - m["cx"], cy - m["cy"]))
                radio_match = 0.65 * max(lado, m["lado"])
                if dist <= radio_match and dist < mejor_dist:
                    mejor_dist = dist
                    mejor_idx = idx

            if mejor_idx is not None:
                memoria[mejor_idx].update({
                    "cx": cx,
                    "cy": cy,
                    "lado": lado,
                    "pts": pts,
                    "visto": ahora
                })
                usados.add(mejor_idx)
            else:
                memoria.append({
                    "id": id_val,
                    "cx": cx,
                    "cy": cy,
                    "lado": lado,
                    "pts": pts,
                    "visto": ahora
                })
                usados.add(len(memoria) - 1)

    # Descartar únicamente fichas que llevan más de TTL_MEMORIA sin verse
    memoria[:] = [m for m in memoria if (ahora - m["visto"]) <= TTL_MEMORIA]
    return memoria

def ordenar_multilinea(fichas_activas):
    """Recorre cada fila de izquierda a derecha hasta agotarla y luego baja a la siguiente."""
    debug_en_mesa = False
    pendientes = []

    for f in fichas_activas:
        if f["id"] == 5:
            debug_en_mesa = True
        elif f["id"] in (1, 2, 3, 6):
            pendientes.append(f)

    if not pendientes:
        return debug_en_mesa, []

    umbral_y = 0.85 * float(np.mean([f["lado"] for f in pendientes]))
    ordenadas = []

    while pendientes:
        idx_semilla = min(range(len(pendientes)), key=lambda i: pendientes[i]["cy"])
        semilla = pendientes.pop(idx_semilla)
        fila = [semilla]

        # 1. Retroceder a la izquierda por si la fila está inclinada hacia arriba
        while True:
            izq = fila[0]
            cand_idx = [
                i for i, f in enumerate(pendientes)
                if f["cx"] <= izq["cx"] and abs(f["cy"] - izq["cy"]) <= umbral_y
            ]
            if not cand_idx:
                break
            mejor_i = max(cand_idx, key=lambda i: pendientes[i]["cx"])
            fila.insert(0, pendientes.pop(mejor_i))

        # 2. Avanzar de izquierda a derecha hasta que no queden más en esta fila
        while True:
            der = fila[-1]
            cand_idx = [
                i for i, f in enumerate(pendientes)
                if f["cx"] >= der["cx"] and abs(f["cy"] - der["cy"]) <= umbral_y
            ]
            if not cand_idx:
                break
            mejor_i = min(cand_idx, key=lambda i: pendientes[i]["cx"])
            fila.append(pendientes.pop(mejor_i))

        # 3. Al no quedar más a la derecha, se guarda la fila y baja a la siguiente
        ordenadas.extend(fila)

    return debug_en_mesa, ordenadas

def dibujar_fichas_detectadas(imagen, fichas_ordenadas, fichas_activas):
    """Dibuja los contornos y etiquetas (#1, #2..., BP, DEBUG) sobre la imagen."""
    for f in fichas_activas:
        poly = f["pts"].astype(np.int32).reshape((-1, 1, 2))
        if f["id"] == 5:
            cv2.polylines(imagen, [poly], True, (0, 165, 255), 2)
            cv2.putText(imagen, "DEBUG", (max(5, int(f["cx"]) - 28), max(20, int(f["cy"]) - 15)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 165, 255), 2)

    num_mov = 0
    for f in fichas_ordenadas:
        poly = f["pts"].astype(np.int32).reshape((-1, 1, 2))
        if f["id"] == 6:
            color = (0, 165, 255)
            etiqueta = "BP"
        else:
            num_mov += 1
            color = (0, 255, 0)
            etiqueta = f"#{num_mov}"

        cv2.polylines(imagen, [poly], True, color, 2)
        cv2.putText(imagen, etiqueta, (max(5, int(f["cx"]) - 15), max(20, int(f["cy"]) - 15)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 255), 2)

def compilar_secuencia(tokens, modo_debug):
    """Precalcula el historial de posiciones/orientaciones para permitir avanzar y retroceder."""
    cargar_nivel()
    x, y, dx, dy = jugadorX, jugadorY, dirX, dirY

    pasos = [{
        "x": x, "y": y, "dx": dx, "dy": dy,
        "cmd": None, "bp_despues": False
    }]
    comandos_brutos = []

    for token in tokens:
        if token == 6:
            if modo_debug:
                pasos[-1]["bp_despues"] = True
                comandos_brutos.append(6)
        elif token in (1, 2, 3):
            if token == 1:
                x += dx
                y += dy
            elif token == 2:
                dx, dy = -dy, dx
            elif token == 3:
                dx, dy = dy, -dx

            pasos.append({
                "x": x, "y": y, "dx": dx, "dy": dy,
                "cmd": token, "bp_despues": False
            })
            comandos_brutos.append(token)

    return pasos, comandos_brutos

def aplicar_paso(pasos, indice):
    global jugadorX, jugadorY, dirX, dirY
    estado = pasos[indice]
    jugadorX = estado["x"]
    jugadorY = estado["y"]
    dirX = estado["dx"]
    dirY = estado["dy"]

def inicializar_camara():
    cap = None
    for idx in (0, 1):
        temp = cv2.VideoCapture(idx, cv2.CAP_V4L2)
        if temp.isOpened():
            cap = temp
            break
        temp.release()

    if cap is None:
        print("Error: No se pudo abrir la cámara con V4L2.")
        sys.exit()

    # MJPG debe configurarse antes de la resolución para 720p @ 30 FPS en webcams USB
    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    cap.set(cv2.CAP_PROP_FPS, 30)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    # Verificar que realmente entrega frames; si no, bajar a 640x480
    ret, _ = cap.read()
    if not ret:
        print("[AVISO] 1280x720 no respondió, volviendo a 640x480.")
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        ret, _ = cap.read()
        if not ret:
            print("Error: La cámara abrió pero no entrega frames.")
            cap.release()
            sys.exit()

    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    print(f"Cámara inicializada con V4L2 en {w}x{h}.")
    return cap

def crear_detector_aruco():
    try:
        dict_aruco = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
        params = cv2.aruco.DetectorParameters()
    except AttributeError:
        dict_aruco = cv2.aruco.Dictionary_get(cv2.aruco.DICT_4X4_50)
        params = cv2.aruco.DetectorParameters_create()

    # Ajustes para fichas pequeñas y mayor estabilidad frente a sombras
    params.minMarkerPerimeterRate = 0.015
    params.adaptiveThreshWinSizeMin = 3
    params.adaptiveThreshWinSizeMax = 23
    params.adaptiveThreshWinSizeStep = 4
    if hasattr(cv2.aruco, "CORNER_REFINE_SUBPIX"):
        params.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX

    try:
        detector = cv2.aruco.ArucoDetector(dict_aruco, params)
    except AttributeError:
        detector = None

    return dict_aruco, params, detector

def main():
    global nivel_actual

    dict_aruco, params, detector = crear_detector_aruco()
    cap = inicializar_camara()
    cargar_nivel()

    ventana = "Interfaz Tangible - Sense HAT"
    cv2.namedWindow(ventana, cv2.WINDOW_NORMAL)

    # Estado de la Máquina de Estados Finita (FSM)
    ESTADO = "ESPERANDO"
    modo_debug = False
    pasos = []
    comandos_brutos = []
    fichas_movimiento = []
    indice_paso = 0
    bp_disparado = False

    memoria_fichas = []
    frame_congelado = None
    debug_en_mesa = False
    fichas_ordenadas = []
    secuencia_mesa = []
    cant_movimientos = 0

    indice_vel = 1  # Inicia en x1.0 (0.8s)
    tiempo_ultimo_paso = 0.0
    ultimo_parpadeo = time.time()
    estado_parpadeo = False

    dibujar_matriz(False, ESTADO)
    print("Sistema inicializado.")
    print("Tarjetas: [1] Avanzar | [2] Derecha | [3] Izquierda | [5] Modo Debug | [6] Breakpoint")
    print("En espera: Izq/Der cambian de nivel (1, 2, 4) | Click central inicia ejecucion.")

    def volver_a_espera():
        nonlocal ESTADO, pasos, comandos_brutos, fichas_movimiento
        nonlocal indice_paso, bp_disparado, frame_congelado
        sense.stick.get_events()
        for _ in range(5):
            cap.grab()
        memoria_fichas.clear()
        cargar_nivel()
        pasos = []
        comandos_brutos = []
        fichas_movimiento = []
        indice_paso = 0
        bp_disparado = False
        frame_congelado = None
        ESTADO = "ESPERANDO"
        dibujar_matriz(False, ESTADO)

    def finalizar_ejecucion():
        global nivel_actual
        if jugadorX == metaX and jugadorY == metaY:
            mostrar_victoria()
            imprimir_resumen(comandos_brutos, nivel_actual)
            nivel_actual = siguiente_nivel(nivel_actual)
        else:
            print("[FIN] No se alcanzó la meta. Reiniciando nivel.")
            sense.clear(R)
            time.sleep(1.2)
        volver_a_espera()

    while True:
        ahora = time.time()

        # 1. PARPADEO ASÍNCRONO DEL JUGADOR
        if ahora - ultimo_parpadeo > 0.25:
            estado_parpadeo = not estado_parpadeo
            dibujar_matriz(estado_parpadeo, ESTADO)
            ultimo_parpadeo = ahora

        # 2. CAPTURA Y DETECCIÓN SOLO EN ESPERA (EN EJECUCIÓN SE USA IMAGEN CONGELADA)
        if ESTADO == "ESPERANDO":
            ret, frame_crudo = cap.read()
            if not ret:
                break

            if detector is not None:
                corners, ids, _ = detector.detectMarkers(frame_crudo)
            else:
                corners, ids, _ = cv2.aruco.detectMarkers(frame_crudo, dict_aruco, parameters=params)

            actualizar_memoria_fichas(memoria_fichas, corners, ids, ahora)
            debug_en_mesa, fichas_ordenadas = ordenar_multilinea(memoria_fichas)
            secuencia_mesa = [f["id"] for f in fichas_ordenadas]
            cant_movimientos = sum(1 for i in secuencia_mesa if i in (1, 2, 3))

            vista = frame_crudo.copy()
            dibujar_fichas_detectadas(vista, fichas_ordenadas, memoria_fichas)
        else:
            # Cámara pausada: trabajamos sobre la captura congelada al dar Play
            vista = frame_congelado.copy()
            if 1 <= indice_paso <= len(fichas_movimiento):
                ficha_activa = fichas_movimiento[indice_paso - 1]
                poly = ficha_activa["pts"].astype(np.int32).reshape((-1, 1, 2))
                color_resalte = (0, 220, 255) if ESTADO == "PAUSADO" else (0, 255, 255)
                cv2.polylines(vista, [poly], True, color_resalte, 4)

        # 3. PROCESAR EVENTOS DEL JOYSTICK DEL SENSE HAT
        for event in sense.stick.get_events():
            if event.action != "pressed":
                continue

            # SELECTOR DE NIVEL MIENTRAS ESTÁ EN ESPERA
            if ESTADO == "ESPERANDO" and event.direction in ("left", "right"):
                if event.direction == "right":
                    nivel_actual = siguiente_nivel(nivel_actual)
                else:
                    nivel_actual = anterior_nivel(nivel_actual)
                cargar_nivel()
                print(f"[NIVEL] Seleccionado Nivel {nivel_actual}")
                dibujar_matriz(False, ESTADO)
                continue

            # CLICK CENTRAL: Play / Pause / Resume
            if event.direction == "middle":
                if ESTADO == "ESPERANDO":
                    if cant_movimientos > 0:
                        modo_debug = debug_en_mesa
                        if not modo_debug:
                            indice_vel = 1

                        # Congelar la imagen con las fichas detectadas antes de ejecutar
                        frame_congelado = vista.copy()
                        fichas_movimiento = [f for f in fichas_ordenadas if f["id"] in (1, 2, 3)]

                        pasos, comandos_brutos = compilar_secuencia(secuencia_mesa, modo_debug)
                        indice_paso = 0
                        bp_disparado = False
                        aplicar_paso(pasos, 0)

                        etiqueta_modo = "DEBUG" if modo_debug else "NORMAL"
                        print(f"\n--- INICIANDO NIVEL {nivel_actual} (MODO {etiqueta_modo}) ---")
                        for cmd in comandos_brutos:
                            print(f"  {NOMBRES_CMD.get(cmd)}")

                        if modo_debug and pasos[0]["bp_despues"]:
                            ESTADO = "PAUSADO"
                            bp_disparado = True
                            print("[BREAKPOINT] Pausado antes del paso 1.")
                        else:
                            ESTADO = "EJECUTANDO"
                            tiempo_ultimo_paso = time.time()

                        dibujar_matriz(False, ESTADO)
                    else:
                        print("[AVISO] No hay bloques de movimiento (1, 2 o 3) en la mesa.")

                elif ESTADO == "EJECUTANDO":
                    ESTADO = "PAUSADO"
                    print(f"[PAUSA] Detenido en paso {indice_paso}/{len(pasos) - 1}.")
                    dibujar_matriz(False, ESTADO)

                elif ESTADO == "PAUSADO":
                    ESTADO = "EJECUTANDO"
                    tiempo_ultimo_paso = time.time()
                    print(f"[RESUME] Reanudando desde paso {indice_paso}/{len(pasos) - 1}.")
                    dibujar_matriz(False, ESTADO)

            # ABAJO: Stop en cualquier ejecución (normal o debug)
            elif event.direction == "down" and ESTADO in ("EJECUTANDO", "PAUSADO"):
                print("[STOP] Ejecución detenida. Reiniciando nivel.")
                volver_a_espera()

            # CONTROLES EXCLUSIVOS DEL MODO DEBUG
            elif modo_debug:
                if ESTADO == "EJECUTANDO":
                    if event.direction == "left":
                        indice_vel = max(0, indice_vel - 1)
                        print(f"[DEBUG] Velocidad: x{VELOCIDADES[indice_vel][0]}")
                    elif event.direction == "right":
                        indice_vel = min(len(VELOCIDADES) - 1, indice_vel + 1)
                        print(f"[DEBUG] Velocidad: x{VELOCIDADES[indice_vel][0]}")
                    elif event.direction == "up":
                        ESTADO = "PAUSADO"
                        print(f"[DEBUG] Pausa inmediata en paso {indice_paso}/{len(pasos) - 1}.")
                        dibujar_matriz(False, ESTADO)

                elif ESTADO == "PAUSADO":
                    if event.direction == "right":
                        if indice_paso < len(pasos) - 1:
                            indice_paso += 1
                            bp_disparado = False
                            aplicar_paso(pasos, indice_paso)
                            cmd_txt = NOMBRES_CMD.get(pasos[indice_paso]["cmd"], "")
                            print(f"[STEP →] Paso {indice_paso}/{len(pasos) - 1}: {cmd_txt}")
                            dibujar_matriz(False, ESTADO)
                        else:
                            finalizar_ejecucion()

                    elif event.direction == "left":
                        if indice_paso > 0:
                            indice_paso -= 1
                            bp_disparado = False
                            aplicar_paso(pasos, indice_paso)
                            print(f"[STEP ←] Retroceso a paso {indice_paso}/{len(pasos) - 1}.")
                            dibujar_matriz(False, ESTADO)

                    elif event.direction == "up":
                        indice_paso = 0
                        bp_disparado = False
                        aplicar_paso(pasos, 0)
                        print("[DEBUG] Reiniciado al paso 0 (en pausa).")
                        dibujar_matriz(False, ESTADO)

        # 4. AVANCE AUTOMÁTICO EN ESTADO EJECUTANDO
        if ESTADO == "EJECUTANDO":
            _, delay_actual = VELOCIDADES[indice_vel]

            if time.time() - tiempo_ultimo_paso >= delay_actual:
                if indice_paso < len(pasos) - 1:
                    if modo_debug and pasos[indice_paso]["bp_despues"] and not bp_disparado:
                        ESTADO = "PAUSADO"
                        bp_disparado = True
                        print(f"[BREAKPOINT] Pausado en paso {indice_paso}/{len(pasos) - 1}.")
                        dibujar_matriz(False, ESTADO)
                    else:
                        indice_paso += 1
                        bp_disparado = False
                        aplicar_paso(pasos, indice_paso)
                        tiempo_ultimo_paso = time.time()

                        if modo_debug:
                            cmd_txt = NOMBRES_CMD.get(pasos[indice_paso]["cmd"], "")
                            print(f"[DEBUG] Paso {indice_paso}/{len(pasos) - 1}: {cmd_txt}")

                        if modo_debug and pasos[indice_paso]["bp_despues"]:
                            ESTADO = "PAUSADO"
                            bp_disparado = True
                            print(f"[BREAKPOINT] Pausado en paso {indice_paso}/{len(pasos) - 1}.")

                        dibujar_matriz(False, ESTADO)
                else:
                    finalizar_ejecucion()

        # 5. INTERFAZ VISUAL EN VENTANA DE VIDEO
        alto, ancho = vista.shape[:2]
        escala_hud = max(0.55, ancho / 1150.0)
        modo_visible = "DEBUG" if (debug_en_mesa if ESTADO == "ESPERANDO" else modo_debug) else "NORMAL"
        color_modo = (0, 165, 255) if modo_visible == "DEBUG" else (0, 255, 0)
        mult_vel = VELOCIDADES[indice_vel][0] if modo_visible == "DEBUG" else 1.0
        total_bloques = cant_movimientos if ESTADO == "ESPERANDO" else len(fichas_movimiento)

        cv2.rectangle(vista, (0, 0), (ancho, 80), (0, 0, 0), -1)
        cv2.putText(vista, f"NIVEL {nivel_actual} | ESTADO: {ESTADO}", (12, 32),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.75 * escala_hud, (0, 255, 255), 2)
        cv2.putText(vista, f"MODO: {modo_visible} | VEL: x{mult_vel} | BLOQUES: {total_bloques}", (12, 65),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65 * escala_hud, color_modo, 2)

        cv2.rectangle(vista, (0, alto - 45), (ancho, alto), (0, 0, 0), -1)
        if ESTADO == "ESPERANDO":
            texto_pie = "Izq/Der: Nivel | Click: PLAY | ID 5: Debug | ID 6: Breakpoint"
            color_pie = (220, 220, 220)
        elif ESTADO == "PAUSADO":
            progreso = f"Paso {indice_paso}/{max(0, len(pasos) - 1)}"
            texto_pie = f"{progreso} | Izq/Der: Step | Arr: Paso 0 | Click: Resume | Abj: Stop"
            color_pie = (0, 200, 255)
        else:
            progreso = f"Paso {indice_paso}/{max(0, len(pasos) - 1)}"
            ayuda = "Izq/Der: Vel | Arr/Click: Pausa | Abj: Stop" if modo_debug else "Click: Pausa | Abj: Stop"
            texto_pie = f"{progreso} | {ayuda}"
            color_pie = (0, 255, 0)

        cv2.putText(vista, texto_pie, (12, alto - 15),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55 * escala_hud, color_pie, 2)

        cv2.imshow(ventana, vista)
        espera_ms = 1 if ESTADO == "ESPERANDO" else 20
        if cv2.waitKey(espera_ms) & 0xFF == ord('q'):
            break

    sense.clear()
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()