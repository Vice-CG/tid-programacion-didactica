# Manual de Usuario: TID Programación Didáctica

Este manual explica cómo montar, instalar y operar el sistema desde cero. Está pensado para un profesor, ayudante o evaluador. El programa que se ejecuta es [`control_matriz.py`](../control_matriz.py).

**Contenido**

1. [Hardware y preparación del espacio](#1-hardware-y-preparación-del-espacio)
2. [Instalación en Raspberry Pi OS](#2-instalación-en-raspberry-pi-os)
3. [Preparación de las fichas físicas](#3-preparación-de-las-fichas-físicas)
4. [Guía de uso](#4-guía-de-uso)
5. [Solución de problemas](#5-solución-de-problemas)

---

## 1. Hardware y preparación del espacio

### Lo que necesitas

| Componente | Notas |
|---|---|
| Raspberry Pi 5 | Con Raspberry Pi OS (escritorio), tarjeta microSD y fuente de poder oficial |
| Raspberry Pi Sense HAT v2 | Conectado a los 40 pines GPIO. **Instálalo con la Pi apagada.** |
| Webcam USB | Validado con una Logitech 720p. Conéctala a un puerto USB 3 (azul) |
| Monitor, teclado y mouse | Para el escritorio y la ventana de apoyo |
| Fichas impresas | Ver [sección 3](#3-preparación-de-las-fichas-físicas) |
| Soporte para la cámara | Trípode, brazo o lámpara articulada para mirar la mesa desde arriba |

### Encuadre de la cámara

- Pon la cámara **sobre la mesa, mirando hacia abajo** (lo más perpendicular posible). Si la cámara queda en ángulo, las fichas lejanas se ven más chicas y más deformadas, y cuesta más detectarlas.
- Todo el espacio de trabajo debe caber en la imagen: las filas de fichas y el lugar donde se pone la ficha de Modo Debug.
- Ajusta la altura mirando la ventana del programa ([sección 4](#41-ejecutar-el-programa)). Cada ficha detectada aparece con contorno verde y un número (`#1`, `#2`…). Si alguna parpadea o no aparece, acerca la cámara. Si hay fichas fuera del cuadro, aléjala.
- Fija bien la cámara. Si se mueve durante la sesión, hay que volver a encuadrarla.

### Iluminación

La iluminación influye mucho en la **estabilidad de la detección** y en los **FPS**. Con poca luz, la webcam alarga el tiempo de exposición: baja la cantidad de imágenes por segundo, aparece ruido y las fichas parpadean.

- Usa luz **uniforme y difusa** sobre toda la mesa, como luz de techo o una lámpara amplia. Evita un solo foco puntual.
- Evita los **reflejos**. El papel brillante, el plástico de plastificado o una mesa barnizada pueden reflejar un punto blanco sobre el marcador y "borrarlo".
- Evita las **sombras marcadas** de la cámara, del soporte o de las manos sobre las fichas.
- No pongas la mesa contra una ventana con sol directo: la luz cambia durante el día.

---

## 2. Instalación en Raspberry Pi OS

Todos los comandos se escriben en una terminal de la Raspberry Pi.

### 2.1 Cambiar la sesión gráfica de Wayland a X11

Con Wayland, la ventana de OpenCV (`cv2.imshow`) falla y **abre ventanas sin fin**. El sistema se validó en **X11**.

```bash
sudo raspi-config
```

1. Entra en **Advanced Options** → **Wayland**.
2. Elige **X11** y acepta.
3. Reinicia: `sudo reboot`.

Para comprobar el cambio, después de reiniciar abre una terminal en el escritorio y escribe:

```bash
echo $XDG_SESSION_TYPE    # debe responder: x11
```

### 2.2 Instalar la librería del Sense HAT (con apt, no con pip)

En Raspberry Pi OS, `pip install sense-hat` falla con el error `externally-managed-environment` (**PEP 668**). Además, la librería necesita `RTIMU`, que no se instala con pip. Por eso se usan los paquetes del sistema:

```bash
sudo apt update
sudo apt install -y python3-sense-hat python3-rtimulib git
```

### 2.3 Descargar el proyecto y crear el entorno virtual

```bash
cd ~
git clone https://github.com/Vice-CG/tid-programacion-didactica.git
cd tid-programacion-didactica
python3 -m venv --system-site-packages .venv
```

La opción `--system-site-packages` permite que el entorno virtual **vea los paquetes instalados con apt** (`sense_hat` y `RTIMU`). Si ya tenías creado un `.venv` sin esa opción, no hace falta borrarlo: abre `.venv/pyvenv.cfg` y deja esta línea así:

```ini
include-system-site-packages = true
```

### 2.4 Instalar OpenCV y NumPy

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

`requirements.txt` instala `opencv-python>=4.7` (trae `cv2.aruco`) y `numpy`. Comprueba que todo quedó bien:

```bash
python3 -c "import cv2, numpy; print('OpenCV', cv2.__version__)"
python3 -c "from sense_hat import SenseHat; SenseHat().show_message('OK')"
```

El primer comando debe mostrar una versión 4.7 o superior. Con el segundo, la palabra **OK** debe recorrer la matriz LED.

> Si usas el OpenCV de apt (`python3-opencv`) en vez del de pip, revisa su versión con el primer comando: algunas versiones de Raspberry Pi OS traen una anterior a 4.7.

---

## 3. Preparación de las fichas físicas

### 3.1 Qué fichas se necesitan

| ID | Ficha | De qué plantilla sale | Cantidad sugerida |
|---|---|---|---|
| 1 | Avanzar | `Plantilla_Movimientos_A4.png` | 17 por hoja |
| 2 | Girar derecha | `Plantilla_Movimientos_A4.png` | 16 por hoja |
| 3 | Girar izquierda | `Plantilla_Movimientos_A4.png` | 16 por hoja |
| 5 | Modo Debug | `Plantilla_Mini_ARUCO_A4.png` (o `Plantilla_ARUCO_A4.png`, más grande) | 1 |
| 6 | Breakpoint | `Plantilla_Mini_ARUCO_A4.png` | 2 o 3 |

Una hoja de movimientos basta para el Nivel 4, que usa 8 Avanzar, 4 Izquierda y 3 Derecha. Imprime más hojas si varios grupos van a trabajar a la vez.

- **Fichas que se ignoran.** Las plantillas ArUco traen otros IDs (0, 4, 7–48) que el programa no usa. Si quedan sobre la mesa no hacen nada, pero conviene retirarlas para no confundir a los niños.
- **Tamaño de la ficha Debug (ID 5).** Puede ser de cualquier tamaño, porque no forma parte del programa.
- **Tamaño de los Breakpoints (ID 6).** Usa la versión **Mini**, del mismo tamaño que las fichas de movimiento. El programa usa el tamaño promedio de las fichas para decidir qué fichas pertenecen a la misma fila, así que mezclar tamaños puede desordenar la lectura.

### 3.2 Impresión

Las plantillas de [`assets/plantillas/`](../assets/plantillas/) son hojas **A4 a 300 DPI** listas para imprimir.

- Imprime al **100 % / tamaño real**, sin "ajustar a la página". Así cada marcador mide unos **1,7 cm** de lado.
- Usa papel **mate**, sin brillo.
- Revisa que el negro salga parejo, sin rayas ni zonas grises. Si la impresora tiene poca tinta, la detección empeora.

### 3.3 Regenerar las plantillas (opcional)

Si se pierden los PNG o quieres reimprimirlos desde el código:

```bash
source .venv/bin/activate
cd assets/plantillas
python3 ../../tools/generador_movimientos.py   # → Plantilla_Movimientos_A4.png
python3 ../../tools/generador.py               # → Plantilla_Mini_ARUCO_A4.png y Plantilla_Mini_APRILTAGS_A4.png
```

Los scripts guardan las imágenes **en la carpeta donde se ejecutan**. Por eso se ejecutan desde `assets/plantillas/`. Las plantillas grandes (`Plantilla_ARUCO_A4.png` y `Plantilla_APRILTAGS_A4.png`, IDs 0–19) se hicieron con otra herramienta y no tienen generador en el repositorio.

### 3.4 Armado sobre cartón

1. **Recorta** cada marcador dejando su **margen blanco** completo alrededor del cuadrado negro. El detector necesita el contraste del borde negro contra el blanco.
2. **Pega** el recorte sobre un rectángulo de cartón, bien plano y sin arrugas. Pon el marcador en la **parte de arriba** de la ficha.
3. En la **parte de abajo**, dibuja o pega una **flecha y el nombre en español**: "Avanzar ↑", "Derecha ↻", "Izquierda ↺", "Debug", "Pausa / Breakpoint".
4. No tapes **nunca** el borde negro ni el margen blanco con cinta, adhesivo, texto o dibujos.
5. Si plastificas las fichas, usa una lámina **mate**: el plástico brillante refleja la luz.

Al programa no le importa hacia dónde gira la ficha: solo usa su posición. La flecha sirve para que el niño sepa qué hace cada ficha.

---

## 4. Guía de uso

### 4.1 Ejecutar el programa

Abre una terminal **en el escritorio de la Pi** (no por SSH, porque el programa abre una ventana):

```bash
cd ~/tid-programacion-didactica
source .venv/bin/activate
python3 control_matriz.py
```

La consola muestra algo como esto:

```
Cámara inicializada con V4L2 en 1280x720.
Sistema inicializado.
Tarjetas: [1] Avanzar | [2] Derecha | [3] Izquierda | [5] Modo Debug | [6] Breakpoint
En espera: Izq/Der cambian de nivel (1, 2, 4) | Click central inicia ejecucion.
```

Para **salir**, pon el foco en la ventana del video y presiona **`Q`**.

### 4.2 Qué muestra la matriz LED

El nivel se dibuja en la matriz 8x8 del Sense HAT, con brillo reducido (`low_light`).

| Color en la matriz | Significado |
|---|---|
| Gris tenue | Sendero del nivel |
| Azul parpadeante | Personaje (esperando o ejecutando) |
| Amarillo parpadeante | Personaje en **pausa** |
| Verde | Meta |
| Check blanco (✓) | Victoria: llegó a la meta |
| Toda la matriz en rojo | Error: terminó el programa sin llegar a la meta |

El personaje siempre parte mirando **hacia la derecha**.

### 4.3 Qué muestra la ventana de apoyo

La ventana *"Interfaz Tangible - Sense HAT"* muestra la imagen de la cámara con:

- **Barra superior:** `NIVEL`, `ESTADO` (ESPERANDO / EJECUTANDO / PAUSADO), `MODO` (NORMAL / DEBUG), `VEL` (velocidad) y `BLOQUES` (cantidad de fichas de movimiento leídas).
- **Contornos en las fichas:**
  - Las fichas de movimiento aparecen en verde, numeradas en orden de ejecución (`#1`, `#2`…).
  - Los Breakpoints aparecen en naranjo con la etiqueta `BP`.
  - La ficha de Modo Debug aparece en naranjo con la etiqueta `DEBUG`.
- **Barra inferior:** los controles del joystick disponibles en ese momento.

Al dar *Play*, **la imagen se congela**: el programa queda fijo aunque alguien mueva las fichas. Durante la ejecución se resalta con un contorno grueso **la ficha que se acaba de ejecutar**.

### 4.4 Armar un programa

- Pon las fichas de **izquierda a derecha**. Si una fila no alcanza, sigue en una **segunda fila más abajo**, como al escribir en un cuaderno. Se leen todas las filas, de arriba hacia abajo.
- Las filas **no tienen que quedar perfectamente rectas**. El programa sigue cada fila de ficha en ficha, así que acepta una inclinación suave. Sí conviene:
  - dejar un **espacio claro entre una fila y la siguiente** (el cartón bajo cada marcador ya ayuda),
  - que dos fichas vecinas de la misma fila no queden a alturas muy distintas.
- Para revisar la lectura, mira en la ventana que los números `#1, #2, …` sigan el orden que quieres y que `BLOQUES` coincida con la cantidad de fichas de movimiento sobre la mesa.
- **Breakpoint (ID 6):** se pone *entre* dos fichas de movimiento, en el punto donde quieres que el programa se detenga.
- **Modo Debug (ID 5):** se pone **en cualquier lugar visible** de la mesa, dentro o fuera de las filas. Cuando la cámara la ve, la barra superior muestra `MODO: DEBUG`.

### 4.5 Niveles

Los niveles son adaptaciones de Blockly Maze y conservan su numeración original.

| Nivel | Desafío | Fichas de la solución |
|---|---|---|
| 1 | Camino recto | Avanzar, Avanzar |
| 2 | Un escalón | Avanzar, Izquierda, Avanzar, Derecha, Avanzar |
| 4 | Escalera de 4 peldaños (sin bucles) | 15 fichas: (Avanzar, Izquierda, Avanzar, Derecha) ×4, sin el último "Derecha" |

- En estado **ESPERANDO**, **Izquierda/Derecha** del joystick cambian de nivel en ciclo (1 → 2 → 4 → 1).
- Al **ganar**, el programa pasa solo al nivel siguiente.
- Si **no se llega a la meta**, el mismo nivel se reinicia.
- El programa solo revisa **dónde termina** el personaje. Si en el camino pisa una casilla apagada (fuera del sendero), no se detiene; el error aparece al final, si no quedó en la meta.

### 4.6 Controles del joystick

**ESPERANDO** (leyendo la mesa)

| Joystick | Acción |
|---|---|
| ← / → | Nivel anterior / siguiente |
| Click central | **Play**: en Modo Normal o en Modo Debug, según si está la ficha ID 5. Necesita al menos una ficha de movimiento |

**Modo Normal** (sin ficha ID 5): velocidad fija x1.0, un paso cada 0,8 s

| Joystick | Ejecutando | En pausa |
|---|---|---|
| Click central | Pausa | Continuar (*Resume*) |
| ↓ | Stop (vuelve a ESPERANDO) | Stop |

En Modo Normal, las fichas de Breakpoint **se ignoran**.

**Modo Debug** (con ficha ID 5), ejecutando

| Joystick | Acción |
|---|---|
| ← | Más lento (x1.0 → x0.5 = 1,6 s por paso) |
| → | Más rápido (x1.0 → x2.0 = 0,4 s por paso) |
| ↑ o Click central | Pausa |
| ↓ | Stop |

**Modo Debug**, en pausa (personaje amarillo)

| Joystick | Acción |
|---|---|
| → | **Paso adelante**: ejecuta una ficha. En el último paso, evalúa si se ganó o no |
| ← | **Paso atrás**: deshace la última ficha |
| ↑ | Vuelve al **paso 0** (inicio), sin salir de la pausa |
| Click central | Continuar ejecutando a la velocidad elegida |
| ↓ | Stop |

La velocidad elegida en Modo Debug se mantiene en la siguiente ejecución en Debug. El Modo Normal siempre corre a x1.0.

> Las direcciones son las que entrega la librería del Sense HAT según cómo esté montada la placa. Si la Pi queda girada, las flechas giran con ella. Pruébalo en ESPERANDO: ← y → deben cambiar de nivel.

### 4.7 Ejemplo 1: resolver el Nivel 2 en Modo Normal

1. Comprueba que **no** esté la ficha ID 5 en la mesa (la barra debe decir `MODO: NORMAL`).
2. En una fila, pon: **Avanzar, Izquierda, Avanzar, Derecha, Avanzar**.
3. En la ventana deben aparecer `#1` a `#5` en ese orden y `BLOQUES: 5`.
4. Con el joystick (→ o ←), elige el **Nivel 2**. La matriz muestra un escalón gris, el personaje azul a la izquierda y la meta verde arriba a la derecha.
5. Presiona el **click central**. El personaje avanza un paso cada 0,8 s.
6. Al llegar a la meta aparece el **check blanco** y la consola muestra la traducción a Python:

   ```
   =============================================
   Congratulations!
   You solved level 2 with 5 lines of Python:
   move_forward() # ↑
   turn_left()    # ↺
   move_forward() # ↑
   turn_right()   # ↻
   move_forward() # ↑
   Are you ready for level 4?
   =============================================
   ```

7. El sistema queda en ESPERANDO con el **Nivel 4** cargado.

Si a mitad de camino quieres detenerte, usa el click central (pausa) o ↓ (stop).

### 4.8 Ejemplo 2: depurar el Nivel 4 con Modo Debug y Breakpoint

Supongamos que un niño armó el Nivel 4 en dos filas y se equivocó en la ficha 12: puso **Izquierda** donde iba **Derecha**.

```
Fila 1:  Avanzar  Izquierda  Avanzar  Derecha  Avanzar  Izquierda  Avanzar  Derecha   [BREAKPOINT]
Fila 2:  Avanzar  Izquierda  Avanzar  Izquierda(✗)  Avanzar  Izquierda  Avanzar
```

1. Pon la ficha **Modo Debug (ID 5)** en una esquina visible de la mesa. La barra debe decir `MODO: DEBUG`.
2. Pon un **Breakpoint (ID 6)** al final de la fila 1, para pausar justo después de la ficha 8. En la ventana debe aparecer con la etiqueta `BP`.
3. Elige el **Nivel 4** y presiona el **click central**. La consola muestra `--- INICIANDO NIVEL 4 (MODO DEBUG) ---` y el programa en Python, con la línea `# --- BREAKPOINT ---` donde corresponde.
4. **Cambia la velocidad.** La primera fila está bien, así que presiona **→** para correr a x2.0. La consola muestra `[DEBUG] Velocidad: x2.0` y luego cada paso (`[DEBUG] Paso 3/15: ...`).
5. **Pausa en el Breakpoint.** Tras la ficha 8, el personaje se pone **amarillo** y la consola muestra `[BREAKPOINT] Pausado en paso 8/15.`. El personaje está a mitad de la escalera.
6. **Avanza paso a paso.** Presiona **→** varias veces. En los pasos 9, 10 y 11 el personaje sigue en el sendero. En el paso 13 sale del sendero gris hacia la izquierda: algo falló justo antes.
7. **Retrocede.** Presiona **←** una vez para volver al paso 12. En la ventana, la ficha resaltada es la **número 12**, el giro equivocado. Puedes usar ↑ para repasar desde el principio, siempre en pausa.
8. Presiona **↓ (Stop)**, cambia esa ficha por **Derecha** y vuelve a presionar **click central**.
9. Cuando llegues a la pausa del Breakpoint, presiona **click central** para continuar hasta el final. Aparece el check de victoria.

Para comparar, retira la ficha ID 5 y ejecuta otra vez: en Modo Normal el Breakpoint se ignora y el programa corre de corrido a x1.0.

---

## 5. Solución de problemas

### Se abren ventanas sin fin o la ventana de OpenCV no responde

La sesión gráfica está en **Wayland**. Cambia a **X11** ([sección 2.1](#21-cambiar-la-sesión-gráfica-de-wayland-a-x11)) y comprueba que `echo $XDG_SESSION_TYPE` responda `x11`. Ejecuta el programa desde una terminal del escritorio, no por SSH.

### `No module named 'RTIMU'`, `No module named 'sense_hat'` o `externally-managed-environment`

- No instales el Sense HAT con `pip` (eso provoca el error de **PEP 668**). Usa `sudo apt install python3-sense-hat python3-rtimulib`.
- El entorno virtual debe ver los paquetes del sistema: revisa que `.venv/pyvenv.cfg` tenga `include-system-site-packages = true`.
- Compruébalo con el entorno activado: `python3 -c "import RTIMU, sense_hat"`.

### "Error al inicializar el Sense HAT"

Apaga la Pi, revisa que el Sense HAT esté bien encajado en los 40 pines y vuelve a encenderla.

### Avisos de GStreamer o la cámara no da imagen

- Pueden aparecer avisos (`WARN`) de GStreamer en la consola. Si después sale `Cámara inicializada con V4L2 en ...`, la cámara funciona y puedes ignorarlos.
- **`[AVISO] 1280x720 no respondió, volviendo a 640x480.`** es el respaldo automático: el programa sigue funcionando, pero con menos resolución. Acerca la cámara para que las fichas se vean más grandes.
- **`Error: No se pudo abrir la cámara con V4L2.`**
  - Revisa el cable USB y prueba otro puerto USB 3.
  - Cierra cualquier otro programa que esté usando la cámara.
  - Revisa con `ls /dev/video*` que el sistema la reconozca. El programa solo prueba los índices **0** y **1**; el comando `v4l2-ctl --list-devices` (paquete `v4l-utils`) muestra qué índice tiene la webcam.
- **`Error: La cámara abrió pero no entrega frames.`** Desconecta la webcam, vuelve a conectarla y reinicia el programa.

### Las fichas no se detectan o parpadean

En la ventana, una ficha que aparece y desaparece casi siempre tiene una de estas causas:

| Causa | Solución |
|---|---|
| Poca luz o luz desigual | Ilumina la mesa de forma pareja ([sección 1](#iluminación)) |
| Reflejos | Usa papel mate, quita el plástico brillante o cambia la lámpara de posición |
| Fichas muy chicas en la imagen | Baja la cámara o acércala a la mesa |
| Borde negro o margen blanco tapados | No toques ni cubras el marcador; recorta dejando el margen blanco |
| Imagen desenfocada o cámara inclinada | Pon la cámara cenital, limpia el lente y vuelve a ajustar la altura |
| Impresión gris o con rayas | Reimprime con más tinta, al 100 % |

El programa ya tolera parpadeos de hasta medio segundo, así que un parpadeo ocasional no afecta. Si una ficha desaparece seguido, la causa es física.

### Las fichas se leen en un orden distinto al esperado

- **Varias filas se juntan en una.** Separa más las filas en vertical.
- **Una fila se parte en dos.** Hay fichas vecinas a alturas muy distintas: alinéalas un poco más.
- **Tamaños mezclados.** Las fichas de movimiento y los Breakpoints deben ser del mismo tamaño ([sección 3.1](#31-qué-fichas-se-necesitan)).

### El click central no hace nada

- Si el sistema está en ESPERANDO, la cámara debe ver al menos una ficha de movimiento (1, 2 o 3). Si no ve ninguna, la consola muestra `[AVISO] No hay bloques de movimiento (1, 2 o 3) en la mesa.`.
- Revisa que `BLOQUES` sea mayor que 0 en la barra superior.

### El Breakpoint no detiene el programa

Los Breakpoints solo funcionan en **Modo Debug**. Revisa que la ficha ID 5 esté a la vista y que la barra diga `MODO: DEBUG` **antes** de dar Play.
