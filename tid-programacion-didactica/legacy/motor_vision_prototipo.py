import cv2
import numpy as np
import sys
import time

def inicializar_camara():
    # Inicialización para Windows usando DirectShow (DSHOW)
    cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)
    
    # Configuraciones de formato
    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 30)
    
    if not cap.isOpened():
        # Plan B por si DirectShow falla
        cap = cv2.VideoCapture(1) 
        if not cap.isOpened():
            print("Error: No se pudo abrir la cámara en el índice 1. Prueba cambiando a 0 o 2.")
            sys.exit()
            
    return cap

def ejecutar_simulacion(comandos):
    # Crear un lienzo blanco de 500x500 pixeles
    mapa = np.ones((500, 500, 3), dtype=np.uint8) * 255
    
    # Dibujar una cuadrícula de referencia
    for i in range(0, 500, 50):
        cv2.line(mapa, (i, 0), (i, 500), (220, 220, 220), 1)
        cv2.line(mapa, (0, i), (500, i), (220, 220, 220), 1)

    # Posición inicial (centro del mapa) y ángulo (0 = derecha)
    x, y = 250, 250
    angulo = 0 
    
    cv2.circle(mapa, (x, y), 10, (0, 0, 255), -1) 
    cv2.imshow("Simulador de Ejecucion", mapa)
    cv2.waitKey(500)

    for cmd in comandos:
        x_ant, y_ant = x, y
        
        if cmd == 1: # Avanzar 50 pixeles
            x += int(50 * np.cos(np.radians(angulo)))
            y -= int(50 * np.sin(np.radians(angulo))) 
            cv2.line(mapa, (x_ant, y_ant), (x, y), (255, 0, 0), 4)
        elif cmd == 2: # Girar derecha (-90 grados)
            angulo -= 90
        elif cmd == 3: # Girar izquierda (+90 grados)
            angulo += 90
        elif cmd in [4, 5, 6, 7]: # Bloques lógicos
            cv2.putText(mapa, f"Leyendo logica: ID {cmd}", (10, 30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 150, 0), 2)
            
        cv2.circle(mapa, (x, y), 8, (255, 0, 0), -1)
        cv2.imshow("Simulador de Ejecucion", mapa)
        cv2.waitKey(800) 
        
        cv2.rectangle(mapa, (0, 0), (500, 40), (255, 255, 255), -1)

    # Punto final verde
    cv2.circle(mapa, (x, y), 10, (0, 255, 0), -1)
    cv2.imshow("Simulador de Ejecucion", mapa)
    cv2.waitKey(2000) 
    cv2.destroyWindow("Simulador de Ejecucion")

def main():
    try:
        aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
        parameters = cv2.aruco.DetectorParameters()
    except AttributeError:
        aruco_dict = cv2.aruco.Dictionary_get(cv2.aruco.DICT_4X4_50)
        parameters = cv2.aruco.DetectorParameters_create()

    cap = inicializar_camara()

    bloques_codigo = {
        0: "PLAY",
        1: "avanzar()",
        2: "girar_derecha()",
        3: "girar_izquierda()",
        4: "if obstaculo:",
        5: "else:",
        6: "while True:",
        7: "break"
    }

    secuencia_ejecutada = False
    tiempo_fin_ejecucion = 0

    print("Motor de Visión Inicializado en Windows. Esperando bloques ArUco...")
    print("Presiona 'Q' para salir.")

    while True:
        ret, frame = cap.read()
        if not ret: break

        try:
            detector = cv2.aruco.ArucoDetector(aruco_dict, parameters)
            corners, ids, rejected = detector.detectMarkers(frame)
        except AttributeError:
            corners, ids, rejected = cv2.aruco.detectMarkers(frame, aruco_dict, parameters=parameters)

        secuencia_actual = []
        
        # Procesar los IDs solo si detecta algo
        if ids is not None:
            cv2.aruco.drawDetectedMarkers(frame, corners, ids)
            marcadores = []
            
            ids_flat = np.ravel(ids)
            for i in range(len(ids_flat)):
                id_marcador = int(ids_flat[i])
                centro_x = np.mean(corners[i][0][:, 0])
                marcadores.append((centro_x, id_marcador))
            
            marcadores.sort(key=lambda x: x[0])
            secuencia_actual = [m[1] for m in marcadores]
            
        # 1. EVALUAR SI SE DEBE EJECUTAR
        if 0 in secuencia_actual and not secuencia_ejecutada:
            comandos = [id for id in secuencia_actual if id != 0]
            print("\n--- SECUENCIA DETECTADA ---")
            if not comandos:
                print("  [Secuencia vacía]")
            else:
                for cmd in comandos:
                    print(f"-> {bloques_codigo.get(cmd, f'ID_{cmd}_DESCONOCIDO')}")
                
                ejecutar_simulacion(comandos)
                
            print("---------------------------\n")
            
            # Limpieza de buffer
            for _ in range(15):
                cap.grab()
                
            secuencia_ejecutada = True
            tiempo_fin_ejecucion = time.time()
        
        # 2. GESTIONAR LA PANTALLA DE BLOQUEO Y COOLDOWN DE 5 SEGUNDOS
        if secuencia_ejecutada:
            tiempo_transcurrido = time.time() - tiempo_fin_ejecucion
            
            # Mantenemos el bloqueo si no han pasado 5 segs, O si la ficha 0 sigue en la mesa
            if tiempo_transcurrido < 5.0 or 0 in secuencia_actual:
                overlay = frame.copy()
                cv2.rectangle(overlay, (0, 0), (640, 480), (0, 0, 0), -1)
                cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
                
                # Textos fijos pidiendo retirar la ficha
                cv2.putText(frame, "EJECUCION COMPLETADA", (120, 180), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
                cv2.putText(frame, "RETIRE LA FICHA 'PLAY' (0)", (90, 240), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                
                tiempo_restante = max(0, int(5 - tiempo_transcurrido))
                
                # Contador que aparece debajo mientras pasan los 5 segundos
                if tiempo_restante > 0:
                    cv2.putText(frame, f"Desbloqueo en {tiempo_restante}s...", (170, 300), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 165, 255), 2)
            else:
                # Ya pasaron 5 segundos y no está la ficha 0
                secuencia_ejecutada = False
                
        # 3. LECTURA NORMAL CUANDO NO HAY BLOQUEO
        else:
            if len(secuencia_actual) > 0:
                cv2.putText(frame, "LEYENDO MESA...", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            else:
                cv2.putText(frame, "Mesa vacia", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (100, 100, 100), 2)

        cv2.imshow("Motor de Vision - Interfaz Tangible", frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()