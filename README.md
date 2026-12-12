# Casa inteligente con garaje (ESP32 + MicroPython)

Proyecto de la asignatura **INF551**. Autor: **Wilson Huallpa Ibarra**.

Maqueta de una casa de dos habitaciones con garaje, controlada por un **ESP32** programado en **MicroPython**. La casa se abre con una clave de 3 botones, el garaje detecta el auto y abre su compuerta solo, las luces exteriores se encienden de noche y todo se puede ver y controlar desde una **página web** que sirve el propio ESP32. La conexión con **Firebase** es opcional.

## Qué hace

| Módulo | Funcionamiento |
|---|---|
| **Puerta principal** | Se abre con la clave de 3 botones (por defecto `1-3-2`). Un servo abre la puerta 3 s y la vuelve a cerrar. Tres claves incorrectas bloquean el teclado 30 s. |
| **Garaje** | Un sensor ultrasonido detecta el auto a menos de 15 cm y un servo abre la compuerta. Cuando el auto entra, la compuerta se cierra y el garaje queda marcado como ocupado (LED rojo). Para salir se mantiene presionado el botón 3 durante 1,5 s, o se usa la web. |
| **Luces automáticas** | Un sensor de luz (LDR) enciende los LEDs del patio y de la habitación al anochecer y los apaga al amanecer. Desde la web se pueden forzar en On u Off. |
| **Clima** | El DHT11 mide temperatura y humedad. |
| **Pantalla LCD** | Muestra temperatura, humedad, estado del garaje (`G:L` libre, `G:O` ocupado) y el estado de la puerta o la clave que se está tecleando. |
| **Página web** | El ESP32 sirve una página (funciona sin internet) con todos los datos, los últimos eventos y botones para abrir la puerta, abrir el garaje y controlar las luces. Los comandos piden una clave. |
| **Firebase (opcional)** | Sube el estado y los eventos a una Realtime Database y lee comandos desde ella. |
| **WiFi** | Prueba en orden las redes configuradas y, si una se cae, reintenta con la siguiente. |

## Componentes

| Componente | Cant. | Función |
|---|---|---|
| ESP32 WROOM WiFi + Bluetooth, 38 pines (USB tipo C, CH340) | 1 | Controlador principal |
| Protoboard de 1660 puntos (21 x 13 cm) | 1 | Montaje de los circuitos |
| Módulo de fuente para protoboard 5 V / 3,3 V (XD-42) | 1 | Alimentación de servos y sensores |
| Adaptador DC de 9 a 12 V, 1 A | 1 | Fuente del módulo (una pila de 9 V no alcanza) |
| Pantalla LCD 16x2 con módulo I2C | 1 | Información local |
| Pulsadores de 4 pines | 3 | Teclado de la clave y salida del garaje |
| Microservomotor (tipo SG90) | 2 | Puerta principal y compuerta del garaje |
| Sensor ultrasonido HY-SRF05 | 1 | Detecta el auto en la entrada |
| Módulo sensor de luz LDR de 4 pines | 1 | Detecta día y noche (salida digital DO) |
| Módulo sensor de temperatura y humedad DHT11 | 1 | Clima |
| LEDs de 5 mm | 5 o más | Garaje libre y ocupado, luz de la habitación, luces del patio |
| Resistencias de 220 Ω | una por LED + 2 | Limitan la corriente de los LEDs y forman el divisor de voltaje del ECHO |
| Capacitor electrolítico 470 µF / 25 V | 1 | Estabiliza la alimentación de los servos |
| Cables jumper macho-hembra | varios | Conexiones |
| Madera, cartón, auto de juguete de 9 x 4 cm | | Maqueta |

Del kit original no se usan: relé, foco, sensor de huella, sensor de línea TCRT5000, controlador L293D, motores, display de 7 segmentos ni potenciómetro.

## Conexiones (pines del ESP32)

| Función | Pin |
|---|---|
| LCD I2C: SDA / SCL | 21 / 22 |
| Botones 1, 2, 3 (con pull-up interno) | 13, 14, 27 |
| Servo de la puerta | 26 |
| Servo de la compuerta del garaje | 25 |
| HY-SRF05: TRIG / ECHO | 5 / 18 |
| LED garaje libre / ocupado | 32 / 33 |
| LDR (salida DO) | 34 |
| LEDs del patio | 23 |
| LED de la habitación | 15 |
| DHT11 | 4 |

Detalles importantes de cableado:

- **Un solo GND común** para el ESP32, el módulo fuente, los servos y los sensores.
- Servos, LCD y HY-SRF05 se alimentan con **5 V** del módulo fuente. El LDR y el DHT11, con **3,3 V**.
- El pin **ECHO** del HY-SRF05 entrega 5 V, pero los pines del ESP32 toleran 3,3 V: usa un **divisor de voltaje** (una resistencia de 220 Ω en serie hacia el pin y dos de 220 Ω en serie hacia GND). El pin **OUT** del sensor se deja sin conectar.
- Pon el **capacitor de 470 µF** en la línea de 5 V de los servos, lo más cerca posible de ellos (pata larga a +5 V, la de la franja a GND).
- Cada LED lleva su **resistencia de 220 Ω**. No conectes más de 2 LEDs a un mismo pin.

## Maqueta (diseño)

- Base: **51 x 35 cm**.
- Casa de techo abierto: **25 x 14 cm**, con dos habitaciones (sala y dormitorio) unidas por un paso sin puerta.
- Garaje pegado a la casa: **13 x 8 cm**, con un acceso de 10 cm. La compuerta es un brazo de cartón de unos 8 cm sobre el servo.
- Zona de electrónica detrás de la casa: **30 x 16 cm**.

## Cómo ejecutarlo

### 1. Requisitos

- ESP32 con firmware de **MicroPython** (puedes instalarlo desde Thonny: *Ejecutar > Configurar intérprete > Instalar o actualizar MicroPython*).
- **Thonny** y un cable USB tipo C.
- Las librerías del LCD I2C `lcd_api.py` e `i2c_lcd.py` (por ejemplo, las del tutorial de Random Nerd Tutorials para LCD I2C en MicroPython).
- Una red WiFi de **2,4 GHz**.

### 2. Archivos del proyecto

| Archivo | Para qué sirve |
|---|---|
| `main.py` | Programa principal (versión `main_web.py`, renombrada) |
| `secretos.py` | Redes WiFi, clave de la web y datos de Firebase |
| `lcd_api.py`, `i2c_lcd.py` | Librerías del LCD |

### 3. Configurar `secretos.py`

```python
REDES = [
    ("NombreDeTuRed", "contraseña"),
    ("OtraRed", "contraseña"),
]
CLAVE_WEB = "1234"            # cámbiala
USAR_FIREBASE = False         # True solo si ya creaste tu base de datos
FIREBASE_URL = "https://TU-PROYECTO-default-rtdb.firebaseio.com"
FIREBASE_AUTH = ""
```

> **No subas `secretos.py` a GitHub** (agrégalo a `.gitignore`): contiene contraseñas.

### 4. Subir y ejecutar

1. Conecta el ESP32 por USB y abre Thonny.
2. Copia al dispositivo los cuatro archivos (*Archivo > Guardar como > Dispositivo MicroPython*).
3. Alimenta los servos con el adaptador conectado al módulo fuente.
4. Reinicia el ESP32. Verás en la consola `Sistema Domótico Unificado Iniciado...` y el LCD mostrará la IP durante 4 s.
5. Desde un celular o PC conectado a la **misma red**, abre `http://` seguida de esa IP.

### 5. Uso

- **Puerta:** presiona brevemente los botones en el orden de la clave (`1`, `3`, `2`).
- **Garaje, entrada:** acerca el auto a menos de 15 cm de la entrada.
- **Garaje, salida:** mantén el botón 3 durante 1,5 s, o usa el botón de la web.
- **Web:** escribe la clave web en el recuadro y usa los botones.

### Rutas de la web

| Ruta | Respuesta |
|---|---|
| `/` | Página de control |
| `/estado` | Estado completo en JSON |
| `/cmd?a=puerta&k=CLAVE` | Abre la puerta |
| `/cmd?a=garaje&k=CLAVE` | Abre el garaje para salir |
| `/cmd?a=patio&v=auto\|on\|off&k=CLAVE` | Luces del patio |
| `/cmd?a=hab&v=auto\|on\|off&k=CLAVE` | Luz de la habitación |

## Firebase (opcional)

1. Crea un proyecto en la consola de Firebase y activa **Realtime Database**.
2. Copia la URL de la base y pégala en `FIREBASE_URL`. Pon `USAR_FIREBASE = True`.
3. El ESP32 escribe en `casa/estado` cada 10 s y en `casa/eventos` con cada suceso, y lee `casa/comandos` cada 4 s.
4. Para dar órdenes, escribe en `casa/comandos`: `puerta: true`, `garaje_salir: true`, `luz_patio` o `luz_hab` con `"auto"`, `"on"` u `"off"`.

Con las reglas de prueba de Firebase cualquiera que conozca la URL puede leer y escribir en la base. Limita las reglas después de la demostración.

## Ajustes útiles (al inicio de `main.py`)

| Constante | Qué cambia |
|---|---|
| `CLAVE_CORRECTA` | Clave de la puerta |
| `BOTON_SALIDA` | Botón que abre el garaje con pulsación larga |
| `DIST_ENTRADA_CM` | Distancia a la que se detecta el auto |
| `LDR_OSCURO` | Pon `0` si las luces se encienden de día |
| `ANG_ABIERTO` / `ANG_CERRADO` | Ángulos de los servos |
| `TIEMPO_SALIDA_MS` | Cuánto queda abierta la compuerta al salir |

## Problemas frecuentes

| Síntoma | Solución |
|---|---|
| El LCD enciende pero no muestra letras | Ajusta el potenciómetro azul de contraste del módulo I2C. |
| El ESP32 se reinicia al mover un servo | Usa el adaptador de 9 a 12 V (no una pila de 9 V) y revisa el capacitor y el GND común. |
| No conecta al WiFi | Verifica que la red sea de 2,4 GHz y que el nombre y la contraseña estén exactos. |
| El garaje marca "ocupado" con el garaje vacío | Mantén el botón 3 para abrir y reiniciar el estado a libre. |
| Las luces están al revés | Cambia `LDR_OSCURO` a `0` o gira el potenciómetro del módulo LDR. |
| La web tarda en responder con Firebase activo | Cada petición HTTPS tarda 1 a 2 s; sube los intervalos `FB_PUBLICAR_MS` y `FB_COMANDOS_MS`. |

## Limitaciones conocidas

- El estado del garaje (libre u ocupado) lo lleva el programa: si un auto se acerca y se va sin entrar, se corrige con la pulsación larga del botón 3.
- La página web solo es accesible desde la misma red WiFi del ESP32.
- Con Firebase activado, el programa se detiene brevemente durante cada petición.