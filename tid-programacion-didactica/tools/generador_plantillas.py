import cv2
import numpy as np

def crear_plantilla_a4_pequena(tipo="aruco"):
    # Tamaño A4 a 300 DPI (píxeles)
    ancho_a4 = 2480
    alto_a4 = 3508
    
    # Crear un lienzo (canvas) completamente blanco
    canvas = np.ones((alto_a4, ancho_a4), dtype=np.uint8) * 255 

    # Configuración de los bloques (más pequeños, estilo Scrabble)
    tamano_marcador = 200  # Aprox 1.7 cm (cuadrado negro)
    margen = 120           # Espacio en blanco alrededor para recortar
    columnas = 7
    filas = 7              # 7x7 = 49 marcadores (límite del diccionario DICT_4X4_50)

    # Centrar la cuadrícula en la hoja
    offset_x = (ancho_a4 - (columnas * (tamano_marcador + margen))) // 2
    offset_y = (alto_a4 - (filas * (tamano_marcador + margen))) // 2

    # Cargar el diccionario correspondiente
    try:
        if tipo == "aruco":
            diccionario = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
        else:
            diccionario = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_APRILTAG_36h11)
    except AttributeError:
        if tipo == "aruco":
            diccionario = cv2.aruco.Dictionary_get(cv2.aruco.DICT_4X4_50)
        else:
            diccionario = cv2.aruco.Dictionary_get(cv2.aruco.DICT_APRILTAG_36h11)

    id_actual = 0
    for fila in range(filas):
        for col in range(columnas):
            # Generar la imagen del marcador
            try:
                img_marcador = cv2.aruco.generateImageMarker(diccionario, id_actual, tamano_marcador)
            except AttributeError:
                img_marcador = cv2.aruco.drawMarker(diccionario, id_actual, tamano_marcador)

            # Calcular coordenadas de pegado
            x_inicio = offset_x + col * (tamano_marcador + margen) + (margen // 2)
            y_inicio = offset_y + fila * (tamano_marcador + margen) + (margen // 2)

            # Pegar el marcador negro sobre el lienzo blanco
            canvas[y_inicio:y_inicio+tamano_marcador, x_inicio:x_inicio+tamano_marcador] = img_marcador
            
            # Escribir el número de ID arriba del marcador con texto más pequeño
            cv2.putText(canvas, f"ID:{id_actual}", (x_inicio, y_inicio - 15), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
            
            id_actual += 1

    # Guardar la hoja terminada
    nombre_archivo = f"Plantilla_Mini_{tipo.upper()}_A4.png"
    cv2.imwrite(nombre_archivo, canvas)
    print(f" Guardada: {nombre_archivo}")

def main():
    print("Generando hojas A4 con marcadores pequeños...")
    crear_plantilla_a4_pequena("aruco")
    crear_plantilla_a4_pequena("apriltags")
    print("\n¡Listo! Tienes 49 mini-marcadores por hoja listos para recortar.")

if __name__ == "__main__":
    main()