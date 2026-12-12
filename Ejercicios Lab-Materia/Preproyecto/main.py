# Autor: Wilson Huallpa Ibarra
# Proyecto: Casa Inteligente y Garaje Automatizado (ESP32 + MicroPython + WiFi)

import network
import socket
import dht
from machine import Pin, PWM, SoftI2C, time_pulse_us
from time import ticks_ms, ticks_diff, ticks_add, sleep_us, sleep_ms
from i2c_lcd import I2cLcd

# ==========================================
# 0. CONFIGURACIÓN ()
# ==========================================
SSID = "POCO X7 Pro"
PASSWORD = "poco1234"

CLAVE_CORRECTA = [1, 3, 2]
BOTON_SALIDA = 3              # mantener este botón abre el garaje desde adentro
PULSACION_LARGA_MS = 1500
TIEMPO_PUERTA_MS = 3000
MAX_FALLOS = 3                # intentos fallidos antes de bloquear
BLOQUEO_MS = 30000
INACTIVIDAD_CLAVE_MS = 5000   # borra la clave a medias tras 5 s sin pulsar

ANG_CERRADO = 0
ANG_ABIERTO = 90

DIST_ENTRADA_CM = 15          # distancia a la que se detecta el auto en la entrada
TIMEOUT_APERTURA_MS = 10000   # si nadie entra o sale, la compuerta se cierra sola
ESPERA_CIERRE_MS = 2000
COOLDOWN_MS = 5000            # tras cerrar, ignora el ultrasonido este tiempo

TCRT_AUTO = 0                 # valor de DO cuando el TCRT5000 ve el auto
LDR_OSCURO = 1                # valor de DO cuando el LDR está a oscuras

# ==========================================
# 1. INICIALIZACIÓN DE HARDWARE Y PINES
# ==========================================

# Pantalla LCD 16x2 I2C
i2c = SoftI2C(scl=Pin(22), sda=Pin(21), freq=100000)
dispositivos = i2c.scan()
lcd = I2cLcd(i2c, dispositivos[0] if dispositivos else 0x27, 2, 16)
lcd.clear()

# Puerta principal (3 botones + microservo)
btn1 = Pin(13, Pin.IN, Pin.PULL_UP)
btn2 = Pin(14, Pin.IN, Pin.PULL_UP)
btn3 = Pin(27, Pin.IN, Pin.PULL_UP)
servo_puerta = PWM(Pin(26), freq=50)

# Garaje (HY-SRF05 + TCRT5000 + servo + 2 LEDs)
trig = Pin(5, Pin.OUT)
echo = Pin(18, Pin.IN)
tcrt = Pin(19, Pin.IN)
led_libre = Pin(32, Pin.OUT)
led_ocupado = Pin(33, Pin.OUT)
servo_garaje = PWM(Pin(25), freq=50)

# Exterior y clima (LDR 4 pines + LEDs patio + LED habitación + DHT11)
ldr = Pin(34, Pin.IN)
luces_patio = Pin(23, Pin.OUT)
luces_hab = Pin(15, Pin.OUT)
sensor_clima = dht.DHT11(Pin(4))

# ==========================================
# 2. FUNCIONES AUXILIARES
# ==========================================

def mover_servo(servo, angulo):
    duty = int(26 + (angulo / 180) * 102)
    servo.duty(duty)


def medir_distancia():
    trig.value(0)
    sleep_us(2)
    trig.value(1)
    sleep_us(10)
    trig.value(0)
    duracion = time_pulse_us(echo, 1, 30000)
    if duracion < 0:
        return 999
    return (duracion * 0.0343) / 2


def escribir_fila(fila, texto):
    texto_fijo = (texto + " " * 16)[:16]
    lcd.move_to(0, fila)
    lcd.putstr(texto_fijo)


def leer_boton():
    if btn1.value() == 0:
        return 1
    if btn2.value() == 0:
        return 2
    if btn3.value() == 0:
        return 3
    return 0


def abrir_garaje(nuevo_estado):
    global estado_garaje, t_apertura
    mover_servo(servo_garaje, ANG_ABIERTO)
    estado_garaje = nuevo_estado
    t_apertura = ticks_ms()
    print("Garaje: compuerta abierta (" + nuevo_estado + ")")


def cerrar_garaje():
    global estado_garaje, t_ultimo_cierre
    mover_servo(servo_garaje, ANG_CERRADO)
    estado_garaje = "CERRADA"
    t_ultimo_cierre = ticks_ms()
    print("Garaje: compuerta cerrada")


def conectar_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        escribir_fila(0, "Conectando WiFi")
        escribir_fila(1, "Espere...")
        wlan.connect(SSID, PASSWORD)
        intentos = 0
        while not wlan.isconnected() and intentos < 20:
            sleep_ms(500)
            intentos += 1
    if wlan.isconnected():
        ip = wlan.ifconfig()[0]
        print("WiFi conectado. IP:", ip)
        escribir_fila(0, "WiFi Conectado")
        escribir_fila(1, ip)
        sleep_ms(4000)
        return ip
    else:
        print("Sin conexión WiFi. Iniciando en modo local.")
        escribir_fila(0, "Sin WiFi")
        escribir_fila(1, "Modo Local")
        sleep_ms(2000)
        return None


def generar_html():
    est_garaje = "OCUPADO" if auto_adentro else "LIBRE"
    col_garaje = "#e74c3c" if auto_adentro else "#2ecc71"
    est_compuerta = "ABIERTA" if estado_garaje != "CERRADA" else "CERRADA"
    est_patio = "ENCENDIDAS (Noche)" if es_de_noche else "APAGADAS (Día)"
    est_hab = "ENCENDIDAS" if luz_hab_encendida else "APAGADAS"

    return """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Casa Domótica ESP32</title>
<style>
  body {{ font-family: Arial, sans-serif; background: #121212; color: #f0f0f0; text-align: center; padding: 15px; margin: 0; }}
  .card {{ background: #1e1e1e; border-radius: 12px; padding: 16px; margin: 12px auto; max-width: 380px; box-shadow: 0 4px 10px rgba(0,0,0,0.4); }}
  h2 {{ color: #4fc3f7; margin: 10px 0; }}
  .dato {{ font-size: 1.1em; margin: 8px 0; }}
  .btn {{ display: block; width: 100%; padding: 14px; margin: 10px 0; font-size: 1em; font-weight: bold; border: none; border-radius: 8px; cursor: pointer; text-decoration: none; color: white; box-sizing: border-box; }}
  .btn-puerta {{ background: #0288d1; }}
  .btn-hab {{ background: #f57c00; }}
  .btn-garaje {{ background: #388e3c; }}
  .btn-act {{ background: #424242; }}
</style>
</head>
<body>
  <h2>Casa Domótica</h2>
  <div class="card">
    <div class="dato">Temperatura: <b>{} &deg;C</b> | Humedad: <b>{}%</b></div>
    <div class="dato">Garaje: <b style="color:{};">{}</b> ({})</div>
    <div class="dato">Luces Patio (LDR): <b>{}</b></div>
    <div class="dato">Luces Habitación: <b>{}</b></div>
  </div>
  <div class="card">
    <a href="/puerta" class="btn btn-puerta">Abrir Puerta Principal (3s)</a>
    <a href="/habitacion" class="btn btn-hab">Encender / Apagar Luz Habitación</a>
    <a href="/garaje" class="btn btn-garaje">Abrir / Cerrar Compuerta Garaje</a>
    <a href="/" class="btn btn-act">Actualizar Estado</a>
  </div>
</body>
</html>""".format(temp, hum, col_garaje, est_garaje, est_compuerta, est_patio, est_hab)

# ==========================================
# 3. VARIABLES DE ESTADO Y ARRANQUE
# ==========================================

mover_servo(servo_puerta, ANG_CERRADO)
mover_servo(servo_garaje, ANG_CERRADO)
luces_patio.value(0)
luces_hab.value(0)

# Puerta principal
intento = []
puerta_abierta = False
mensaje_error_puerta = False
t_puerta = 0
fallos = 0
bloqueado = False
t_bloqueo = 0
t_ultimo_digito = 0
boton_actual = 0
t_cambio_boton = 0
t_press = 0
salida_disparada = False
pedir_salida = False

# Garaje: CERRADA, ENTRANDO, SALIENDO, ESPERA
estado_garaje = "CERRADA"
t_apertura = 0
t_espera = 0
t_lectura_garaje = 0
t_ultimo_cierre = ticks_add(ticks_ms(), -COOLDOWN_MS)
auto_adentro = False
cnt_tcrt = 0
cnt_cerca = 0

# Luces
es_de_noche = False
luz_hab_encendida = False
cnt_ldr = 0
t_ldr = 0

# Clima / LCD
temp = 0
hum = 0
t_clima = 0
texto_fila0_anterior = ""
texto_fila1_anterior = ""

ip_asignada = conectar_wifi()

# Servidor Web no bloqueante
servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
servidor.bind(('', 80))
servidor.listen(5)
servidor.settimeout(0.02)

print("Sistema Domótico Unificado con WiFi Iniciado...")

# ==========================================
# 4. BUCLE PRINCIPAL (NO BLOQUEANTE)
# ==========================================
while True:
    ahora = ticks_ms()

    # ------------------------------------------
    # TAREA A: Botones, clave y puerta principal
    # ------------------------------------------
    b = leer_boton()
    if b != boton_actual and ticks_diff(ahora, t_cambio_boton) > 40:
        t_cambio_boton = ahora
        if boton_actual == 0:
            boton_actual = b
            t_press = ahora
            salida_disparada = False
        elif b == 0:
            if not salida_disparada and not bloqueado:
                t_ultimo_digito = ahora
                mensaje_error_puerta = False
                intento.append(boton_actual)
                print("Clave ingresada:", intento)

                if len(intento) == 3:
                    if intento == CLAVE_CORRECTA:
                        print(">> Acceso Permitido")
                        mover_servo(servo_puerta, ANG_ABIERTO)
                        puerta_abierta = True
                        t_puerta = ahora
                        fallos = 0
                    else:
                        print(">> Clave Incorrecta")
                        mensaje_error_puerta = True
                        t_puerta = ahora
                        fallos += 1
                        if fallos >= MAX_FALLOS:
                            bloqueado = True
                            t_bloqueo = ahora
                            fallos = 0
                            print(">> Bloqueado por intentos fallidos")
                    intento = []
            boton_actual = 0

    if (boton_actual == BOTON_SALIDA and not salida_disparada
            and ticks_diff(ahora, t_press) >= PULSACION_LARGA_MS):
        salida_disparada = True
        pedir_salida = True
        print(">> Salida del garaje solicitada")

    if intento and ticks_diff(ahora, t_ultimo_digito) > INACTIVIDAD_CLAVE_MS:
        intento = []

    if puerta_abierta and ticks_diff(ahora, t_puerta) >= TIEMPO_PUERTA_MS:
        mover_servo(servo_puerta, ANG_CERRADO)
        puerta_abierta = False
        print(">> Puerta cerrada automáticamente")

    if mensaje_error_puerta and ticks_diff(ahora, t_puerta) >= 2000:
        mensaje_error_puerta = False

    if bloqueado and ticks_diff(ahora, t_bloqueo) >= BLOQUEO_MS:
        bloqueado = False
        print(">> Bloqueo terminado")

    # ------------------------------------------
    # TAREA B: Garaje (lectura cada 200 ms)
    # ------------------------------------------
    if ticks_diff(ahora, t_lectura_garaje) >= 200:
        t_lectura_garaje = ahora
        dist = medir_distancia()

        lectura = (tcrt.value() == TCRT_AUTO)
        if lectura != auto_adentro:
            cnt_tcrt += 1
            if cnt_tcrt >= 3:
                auto_adentro = lectura
                cnt_tcrt = 0
        else:
            cnt_tcrt = 0

        led_libre.value(0 if auto_adentro else 1)
        led_ocupado.value(1 if auto_adentro else 0)

        if dist < DIST_ENTRADA_CM:
            cnt_cerca += 1
        else:
            cnt_cerca = 0

        if estado_garaje == "CERRADA":
            if (cnt_cerca >= 2 and not auto_adentro
                    and ticks_diff(ahora, t_ultimo_cierre) > COOLDOWN_MS):
                print("Garaje: auto detectado (%.1f cm)" % dist)
                abrir_garaje("ENTRANDO")
            elif pedir_salida and auto_adentro:
                abrir_garaje("SALIENDO")

        elif estado_garaje == "ENTRANDO":
            if auto_adentro:
                print("Garaje: auto estacionado, cerrando pronto")
                estado_garaje = "ESPERA"
                t_espera = ahora
            elif ticks_diff(ahora, t_apertura) > TIMEOUT_APERTURA_MS:
                print("Garaje: nadie entró, cerrando")
                cerrar_garaje()

        elif estado_garaje == "SALIENDO":
            # Espera a que salga del TCRT5000 y despeje el ultrasonido exterior
            if not auto_adentro and cnt_cerca == 0:
                print("Garaje: auto salió, cerrando pronto")
                estado_garaje = "ESPERA"
                t_espera = ahora
            elif ticks_diff(ahora, t_apertura) > TIMEOUT_APERTURA_MS:
                print("Garaje: el auto no salió, cerrando")
                cerrar_garaje()

        pedir_salida = False

    if estado_garaje == "ESPERA" and ticks_diff(ahora, t_espera) >= ESPERA_CIERRE_MS:
        cerrar_garaje()

    # ------------------------------------------
    # TAREA C: Luces automáticas patio con LDR (cada 500 ms)
    # ------------------------------------------
    if ticks_diff(ahora, t_ldr) >= 500:
        t_ldr = ahora
        oscuro = (ldr.value() == LDR_OSCURO)
        if oscuro != es_de_noche:
            cnt_ldr += 1
            if cnt_ldr >= 3:
                es_de_noche = oscuro
                cnt_ldr = 0
                luces_patio.value(1 if es_de_noche else 0)
                print("Luces patio:", "encendidas" if es_de_noche else "apagadas")
        else:
            cnt_ldr = 0

    # ------------------------------------------
    # TAREA D: DHT11 (cada 2000 ms)
    # ------------------------------------------
    if ticks_diff(ahora, t_clima) >= 2000:
        t_clima = ahora
        try:
            sensor_clima.measure()
            temp = sensor_clima.temperature()
            hum = sensor_clima.humidity()
        except OSError:
            pass

    # ------------------------------------------
    # TAREA E: Actualización inteligente del LCD
    # ------------------------------------------
    estado_g = "O" if auto_adentro else "L"
    fila0 = "T:{}C H:{}% G:{}".format(temp, hum, estado_g)
    if fila0 != texto_fila0_anterior:
        escribir_fila(0, fila0)
        texto_fila0_anterior = fila0

    if puerta_abierta:
        fila1 = "Acceso Permitido"
    elif mensaje_error_puerta:
        fila1 = "Clave Incorrecta"
    elif bloqueado:
        fila1 = "Bloqueado"
    elif len(intento) > 0:
        fila1 = "Clave: " + "* " * len(intento)
    else:
        fila1 = "Puerta: Cerrada"

    if fila1 != texto_fila1_anterior:
        escribir_fila(1, fila1)
        texto_fila1_anterior = fila1

    # ------------------------------------------
    # TAREA F: Servidor Web (No bloqueante)
    # ------------------------------------------
    try:
        conn, addr = servidor.accept()
        conn.settimeout(0.5)
        peticion = conn.recv(1024).decode('utf-8')

        if "GET /puerta " in peticion:
            mover_servo(servo_puerta, ANG_ABIERTO)
            puerta_abierta = True
            mensaje_error_puerta = False
            bloqueado = False
            t_puerta = ahora
            print("Web: puerta abierta")

        elif "GET /habitacion " in peticion:
            luz_hab_encendida = not luz_hab_encendida
            luces_hab.value(1 if luz_hab_encendida else 0)
            print("Web: luz habitación", "ON" if luz_hab_encendida else "OFF")

        elif "GET /garaje " in peticion:
            if estado_garaje == "CERRADA":
                abrir_garaje("SALIENDO" if auto_adentro else "ENTRANDO")
            else:
                cerrar_garaje()

        respuesta = generar_html()
        conn.send("HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nConnection: close\r\n\r\n")
        conn.sendall(respuesta.encode('utf-8'))
        conn.close()
    except OSError:
        pass

    sleep_ms(10)
