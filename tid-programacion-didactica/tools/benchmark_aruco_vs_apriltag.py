import cv2
import sys
import numpy as np
import time

def main():
    # 1. Diccionarios de OpenCV (ArUco y AprilTags)
    try:
        aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
        apriltag_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_APRILTAG_36h11)
        parameters = cv2.aruco.DetectorParameters()
    except AttributeError:
        aruco_dict = cv2.aruco.Dictionary_get(cv2.aruco.DICT_4X4_50)
        apriltag_dict = cv2.aruco.Dictionary_get(cv2.aruco.DICT_APRILTAG_36h11)
        parameters = cv2.aruco.DetectorParameters_create()

    # Si tu cámara demora en Windows, recuerda cambiar esto a cv2.VideoCapture(0, cv2.CAP_DSHOW)
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: No se pudo abrir la cámara.")
        sys.exit()

    print("¡Benchmark Oficial Iniciado: ArUco vs AprilTags!")
    print("Controles: [1] ArUco | [2] AprilTags | [Q] Salir")
    
    modo_actual = 1  # 1 = ArUco, 2 = AprilTags
    
    # Variables de control de tiempo
    prev_frame_time = time.time()
    
    # Variables para SUAVIZAR la lectura en pantalla
    fps_suavizado = 0.0
    latencia_suavizada = 0.0

    try:
        while True:
            ret, frame = cap.read()
            if not ret: break
            
            new_frame_time = time.time()
            start_process_time = time.time()
            
            texto_pantalla = ""
            diccionario_activo = aruco_dict if modo_actual == 1 else apriltag_dict

            # ==========================================
            # MOTOR DE DETECCIÓN (Cambia según el modo)
            # ==========================================
            try:
                detector = cv2.aruco.ArucoDetector(diccionario_activo, parameters)
                corners, ids, rejected = detector.detectMarkers(frame)
            except AttributeError:
                corners, ids, rejected = cv2.aruco.detectMarkers(frame, diccionario_activo, parameters=parameters)

            if ids is not None:
                cv2.aruco.drawDetectedMarkers(frame, corners, ids)
                nombre_marcador = "ArUco" if modo_actual == 1 else "AprilTags"
                texto_pantalla = f"{nombre_marcador} detectados: {len(ids)}"
            else:
                texto_pantalla = "Esperando marcadores..."

            # ==========================================
            # CÁLCULO SUAVIZADO DE MÉTRICAS (Filtro paso bajo)
            # ==========================================
            end_process_time = time.time()
            latencia_actual = (end_process_time - start_process_time) * 1000
            
            fps_actual = 1 / (new_frame_time - prev_frame_time) if (new_frame_time - prev_frame_time) > 0 else 30
            prev_frame_time = new_frame_time

            # Fórmula mágica: 90% memoria histórica + 10% valor actual (elimina el parpadeo rápido)
            if fps_suavizado == 0: 
                fps_suavizado = fps_actual
                latencia_suavizada = latencia_actual
            else:
                fps_suavizado = (fps_suavizado * 0.90) + (fps_actual * 0.10)
                latencia_suavizada = (latencia_suavizada * 0.90) + (latencia_actual * 0.10)

            # ==========================================
            # INTERFAZ GRÁFICA
            # ==========================================
            modo_texto = "MODO: ARUCO (4x4_50)" if modo_actual == 1 else "MODO: APRILTAGS (36h11)"
            color_modo = (0, 255, 255) if modo_actual == 1 else (255, 100, 0)
            
            cv2.rectangle(frame, (0, 0), (640, 40), (0,0,0), -1) 
            cv2.putText(frame, modo_texto, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color_modo, 2)
            # Imprimimos los valores suavizados para que sean legibles
            cv2.putText(frame, f"FPS: {int(fps_suavizado)} | IA: {latencia_suavizada:.1f} ms", (340, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            cv2.putText(frame, texto_pantalla, (10, frame.shape[0] - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

            cv2.imshow("TUI Benchmark: ArUco vs AprilTags", frame)

            # --- ESCUCHA DE TECLADO ---
            key = cv2.waitKey(1) & 0xFF
            if key == ord('1'):
                modo_actual = 1
                print("Cambiando a ArUco")
            elif key == ord('2'):
                modo_actual = 2
                print("Cambiando a AprilTags")
            elif key == ord('q'):
                break

    except KeyboardInterrupt:
        pass
    finally:
        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()