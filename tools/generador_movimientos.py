import cv2
import numpy as np

def crear_plantilla_acciones():
    # Tamaño A4 a 300 DPI (píxeles)
    ancho_a4 = 2480
    alto_a4 = 3508
    
    # Crear un lienzo (canvas) completamente blanco
    canvas = np.ones((alto_a4, ancho_a4), dtype=np.uint8) * 255 

    # Configuración de los bloques
    tamano_marcador = 200  # Aprox 1.7 cm (cuadrado negro)
    margen = 120           # Espacio en blanco alrededor para recortar
    columnas = 7
    filas = 7              # 7x7 = 49 marcadores por hoja

    # Centrar la cuadrícula en la hoja
    offset_x = (ancho_a4 - (columnas * (tamano_marcador + margen))) // 2
    offset_y = (alto_a4 - (filas * (tamano_marcador + margen))) // 2

    # Cargar el diccionario ArUco
    try:
        diccionario = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    except AttributeError:
        diccionario = cv2.aruco.Dictionary_get(cv2.aruco.DICT_4X4_50)

    # Solo marcadores 1, 2 y 3 (Avanzar, Derecha, Izquierda)
    ids_acciones = [
        (1, "Avanzar"),
        (2, "Derecha"),
        (3, "Izquierda")
    ]

    contador = 0
    for fila in range(filas):
        for col in range(columnas):
            # Rotar cíclicamente entre 1, 2 y 3
            id_actual, etiqueta = ids_acciones[contador % len(ids_acciones)]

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
            
            # Escribir el número de ID y la acción arriba del marcador
            cv2.putText(canvas, f"ID:{id_actual} {etiqueta}", (x_inicio - 15, y_inicio - 15), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
            
            contador += 1

    # Guardar la hoja terminada
    nombre_archivo = "Plantilla_Movimientos_A4.png"
    cv2.imwrite(nombre_archivo, canvas)
    print(f" Guardada: {nombre_archivo}")

def main():
    print("Generando hoja A4 con marcadores de movimiento...")
    crear_plantilla_acciones()
    print("\n¡Listo! Tienes 49 mini-marcadores de movimiento listos para recortar.")

if __name__ == "__main__":
    main()