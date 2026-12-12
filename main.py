from machine import Pin, PWM, SoftI2C, time_pulse_us
from time import ticks_ms, ticks_diff, ticks_add, sleep_us, sleep_ms
from i2c_lcd import I2cLcd
import dht
import network
import socket
import json
import gc

import secretos   # redes WiFi, clave web y datos de Firebase

USAR_FIREBASE = secretos.USAR_FIREBASE
if USAR_FIREBASE:
    try:
        import urequests as requests
    except ImportError:
        import requests

# ==========================================
# 0. CONFIGURACIÓN (ajusta aquí)
# ==========================================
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
CONFIRMA_ENTRADA = 5          # lecturas (x 200 ms) sin auto frente al sensor = ya entró
TIEMPO_SALIDA_MS = 6000       # tiempo que queda abierta la compuerta al salir

LDR_OSCURO = 1                # valor de DO cuando el LDR está a oscuras

PUERTO_WEB = 80
RECONECTAR_WIFI_MS = 20000
FB_PUBLICAR_MS = 10000        # cada cuánto se sube el estado a Firebase
FB_COMANDOS_MS = 4000         # cada cuánto se leen comandos de Firebase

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

# Garaje (HY-SRF05 + servo + 2 LEDs)
trig = Pin(5, Pin.OUT)
echo = Pin(18, Pin.IN)
led_libre = Pin(32, Pin.OUT)
led_ocupado = Pin(33, Pin.OUT)
servo_garaje = PWM(Pin(25), freq=50)

# Exterior y clima (LDR 4 pines + LEDs patio + LED habitación + DHT11)
ldr = Pin(34, Pin.IN)
luces_patio = Pin(23, Pin.OUT)
luces_hab = Pin(15, Pin.OUT)
sensor_clima = dht.DHT11(Pin(4))

# WiFi
wlan = network.WLAN(network.STA_IF)
wlan.active(True)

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
    # Rellena con espacios hasta 16 caracteres para evitar parpadeos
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


def registrar_evento(texto):
    # Guarda los últimos eventos para la web (y los pendientes para Firebase)
    eventos.append([ticks_ms() // 1000, texto])
    if len(eventos) > 6:
        eventos.pop(0)
    if USAR_FIREBASE:
        eventos_fb.append(texto)
        if len(eventos_fb) > 10:
            eventos_fb.pop(0)
    print("Evento:", texto)


def abrir_garaje(nuevo_estado):
    global estado_garaje, t_apertura
    mover_servo(servo_garaje, ANG_ABIERTO)
    estado_garaje = nuevo_estado
    t_apertura = ticks_ms()
    registrar_evento("Garaje abierto (" + nuevo_estado.lower() + ")")


def cerrar_garaje():
    global estado_garaje, t_ultimo_cierre
    mover_servo(servo_garaje, ANG_CERRADO)
    estado_garaje = "CERRADA"
    t_ultimo_cierre = ticks_ms()
    print("Garaje: compuerta cerrada")

# ------------------------------------------
# WiFi
# ------------------------------------------

def conectar_wifi(timeout_s=15):
    # Conexión inicial (bloqueante): prueba primero las redes que se ven
    try:
        visibles = [r[0].decode() for r in wlan.scan()]
    except Exception:
        visibles = []
    candidatas = [r for r in secretos.REDES if r[0] in visibles] or secretos.REDES
    for ssid, clave in candidatas:
        print("WiFi: conectando a", ssid)
        escribir_fila(1, ssid)
        wlan.connect(ssid, clave)
        t0 = ticks_ms()
        while not wlan.isconnected() and ticks_diff(ticks_ms(), t0) < timeout_s * 1000:
            sleep_ms(200)
        if wlan.isconnected():
            return True
        wlan.disconnect()
    return False


def wifi_tick(ahora):
    # Si se cae el WiFi, reintenta con la siguiente red cada 20 s
    global t_wifi, red_idx
    if wlan.isconnected():
        return
    if ticks_diff(ahora, t_wifi) >= RECONECTAR_WIFI_MS:
        t_wifi = ahora
        ssid, clave = secretos.REDES[red_idx % len(secretos.REDES)]
        red_idx += 1
        print("WiFi: reintentando con", ssid)
        try:
            wlan.connect(ssid, clave)
        except OSError as e:
            print("WiFi error:", e)

# ------------------------------------------
# Servidor web
# ------------------------------------------

PAGINA = '''<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Casa inteligente</title>
<style>
body{font-family:system-ui,sans-serif;margin:auto;padding:12px;max-width:520px;background:#f2f4f7;color:#1a202c}
h1{font-size:20px;margin:4px 0}
.c{background:#fff;border-radius:12px;padding:12px;margin:10px 0;box-shadow:0 1px 3px #0002}
.c h2{font-size:14px;margin:0 0 8px;color:#4a5568}
.r{display:flex;justify-content:space-between;padding:3px 0}
.b{display:flex;gap:6px;margin-top:8px}
button{flex:1;padding:12px 6px;border:0;border-radius:10px;background:#2b6cb0;color:#fff;font-size:15px}
button.s{background:#a0aec0}
button.on{background:#2f855a}
input{width:100%;box-sizing:border-box;padding:10px;font-size:16px;border:1px solid #cbd5e0;border-radius:8px}
#m{min-height:20px;font-size:14px;color:#2b6cb0;margin-top:6px}
ul{margin:0;padding-left:18px;font-size:13px}
@media (prefers-color-scheme:dark){body{background:#1a202c;color:#edf2f7}.c{background:#2d3748}.c h2{color:#a0aec0}input{background:#1a202c;color:#edf2f7;border-color:#4a5568}}
</style></head><body>
<h1>Casa inteligente</h1>
<div id="st" style="font-size:13px">Conectando...</div>
<div class="c"><h2>Clima</h2>
<div class="r"><span>Temperatura</span><b id="t">-</b></div>
<div class="r"><span>Humedad</span><b id="h">-</b></div></div>
<div class="c"><h2>Puerta principal</h2>
<div class="r"><span>Estado</span><b id="p">-</b></div>
<div class="b"><button onclick="cmd('puerta','')">Abrir puerta</button></div></div>
<div class="c"><h2>Garaje</h2>
<div class="r"><span>Estado</span><b id="g">-</b></div>
<div class="r"><span>Compuerta</span><b id="cp">-</b></div>
<div class="b"><button onclick="cmd('garaje','')">Abrir para salir</button></div></div>
<div class="c"><h2>Luces</h2>
<div class="r"><span>Es de noche</span><b id="n">-</b></div>
<div class="r"><span>Patio</span><b id="lp">-</b></div>
<div class="b" id="bp"><button data-m="auto" onclick="cmd('patio','auto')">Auto</button><button data-m="on" onclick="cmd('patio','on')">On</button><button data-m="off" onclick="cmd('patio','off')">Off</button></div>
<div class="r" style="margin-top:10px"><span>Habitación</span><b id="lh">-</b></div>
<div class="b" id="bh"><button data-m="auto" onclick="cmd('hab','auto')">Auto</button><button data-m="on" onclick="cmd('hab','on')">On</button><button data-m="off" onclick="cmd('hab','off')">Off</button></div></div>
<div class="c"><h2>Clave de la web</h2>
<input id="k" type="password" placeholder="Clave para enviar comandos">
<div id="m"></div></div>
<div class="c"><h2>Últimos eventos</h2><ul id="ev"></ul></div>
<script>
var $=function(i){return document.getElementById(i)};
$("k").value=localStorage.getItem("k")||"";
function marcar(id,modo){var bs=$(id).children;for(var i=0;i<bs.length;i++){bs[i].className=bs[i].dataset.m===modo?"on":"s"}}
function est(){fetch("/estado").then(function(r){return r.json()}).then(function(d){
$("st").textContent="Red: "+d.red+" · IP "+d.ip;
$("t").textContent=d.temp+" °C";$("h").textContent=d.hum+" %";
$("p").textContent=d.puerta+(d.bloqueado?" (clave bloqueada)":"");
$("g").textContent=d.garaje;$("cp").textContent=d.compuerta.toLowerCase();
$("n").textContent=d.noche?"sí":"no";
$("lp").textContent=d.patio?"encendida":"apagada";$("lh").textContent=d.hab?"encendida":"apagada";
marcar("bp",d.modo_patio);marcar("bh",d.modo_hab);
var u=$("ev");u.innerHTML="";
d.ev.slice().reverse().forEach(function(e){var li=document.createElement("li");li.textContent="hace "+(d.up-e[0])+" s: "+e[1];u.appendChild(li)})
}).catch(function(){$("st").textContent="Sin conexión con el ESP32"})}
function cmd(a,v){var k=$("k").value;localStorage.setItem("k",k);
fetch("/cmd?a="+a+"&v="+v+"&k="+encodeURIComponent(k)).then(function(r){return r.json()}).then(function(d){$("m").textContent=d.msg;est()}).catch(function(){$("m").textContent="Error de red"})}
setInterval(est,2000);est();
</script></body></html>'''


def url_decode(s):
    s = s.replace("+", " ")
    partes = s.split("%")
    r = partes[0]
    for p in partes[1:]:
        try:
            r += chr(int(p[:2], 16)) + p[2:]
        except ValueError:
            r += "%" + p
    return r


def parsear_peticion(linea):
    # linea: "GET /cmd?a=puerta&k=1234 HTTP/1.1"
    partes = linea.split(" ")
    if len(partes) < 2 or partes[0] != "GET":
        return None, {}
    destino = partes[1]
    if "?" in destino:
        ruta, consulta = destino.split("?", 1)
    else:
        ruta, consulta = destino, ""
    params = {}
    for par in consulta.split("&"):
        if "=" in par:
            nombre, valor = par.split("=", 1)
            params[nombre] = url_decode(valor)
    return ruta, params


def estado_dict():
    conectado = wlan.isconnected()
    return {
        "temp": temp,
        "hum": hum,
        "garaje": "ocupado" if auto_adentro else "libre",
        "compuerta": estado_garaje,
        "puerta": "abierta" if puerta_abierta else "cerrada",
        "bloqueado": bloqueado,
        "noche": es_de_noche,
        "patio": patio_on,
        "hab": hab_on,
        "modo_patio": modo_patio,
        "modo_hab": modo_hab,
        "red": wlan.config("essid") if conectado else "",
        "ip": wlan.ifconfig()[0] if conectado else "",
        "up": ticks_ms() // 1000,
        "ev": eventos,
    }


def ejecutar_comando(params):
    # Los comandos solo levantan banderas; el bucle principal las ejecuta
    global pedir_puerta_web, pedir_salida, modo_patio, modo_hab
    global fallos_web, t_fallo_web
    ahora = ticks_ms()
    if fallos_web >= 3:
        if ticks_diff(ahora, t_fallo_web) < 30000:
            return False, "Bloqueado 30 s por clave incorrecta"
        fallos_web = 0
    if params.get("k", "") != secretos.CLAVE_WEB:
        fallos_web += 1
        t_fallo_web = ahora
        registrar_evento("Clave web incorrecta")
        return False, "Clave incorrecta"
    fallos_web = 0

    accion = params.get("a", "")
    valor = params.get("v", "")
    if accion == "puerta":
        pedir_puerta_web = True
        return True, "Abriendo puerta"
    if accion == "garaje":
        pedir_salida = True
        return True, "Abriendo garaje (si está cerrado)"
    if accion == "patio" and valor in ("auto", "on", "off"):
        modo_patio = valor
        return True, "Patio: " + valor
    if accion == "hab" and valor in ("auto", "on", "off"):
        modo_hab = valor
        return True, "Habitación: " + valor
    return False, "Comando desconocido"


def responder(conn, cuerpo, tipo="text/html; charset=utf-8", codigo="200 OK"):
    datos = cuerpo.encode() if isinstance(cuerpo, str) else cuerpo
    cabecera = ("HTTP/1.1 {}\r\nContent-Type: {}\r\nContent-Length: {}\r\n"
                "Cache-Control: no-store\r\nConnection: close\r\n\r\n").format(
                    codigo, tipo, len(datos))
    conn.sendall(cabecera.encode())
    conn.sendall(datos)


def atender_web():
    try:
        conn, direccion = servidor.accept()
    except OSError:
        return                       # nadie está pidiendo nada
    try:
        conn.settimeout(1.0)
        peticion = conn.recv(1024)
        if not peticion:
            return
        linea = peticion.split(b"\r\n", 1)[0].decode()
        ruta, params = parsear_peticion(linea)
        if ruta == "/":
            responder(conn, PAGINA)
        elif ruta == "/estado":
            responder(conn, json.dumps(estado_dict()), "application/json")
        elif ruta == "/cmd":
            ok, msg = ejecutar_comando(params)
            responder(conn, json.dumps({"ok": ok, "msg": msg}), "application/json")
        elif ruta == "/favicon.ico":
            responder(conn, "", "text/plain", "204 No Content")
        else:
            responder(conn, "No encontrado", "text/plain", "404 Not Found")
    except Exception as e:
        print("Web error:", e)
    finally:
        conn.close()
        gc.collect()

# ------------------------------------------
# Firebase (Realtime Database por REST)
# ------------------------------------------

def fb_url(ruta):
    url = secretos.FIREBASE_URL.rstrip("/") + "/" + ruta + ".json"
    if secretos.FIREBASE_AUTH:
        url += "?auth=" + secretos.FIREBASE_AUTH
    return url


def firebase_publicar():
    datos = estado_dict()
    datos["ts"] = {".sv": "timestamp"}      # hora del servidor de Firebase
    r = requests.patch(fb_url("casa/estado"), data=json.dumps(datos))
    r.close()


def firebase_eventos():
    r = requests.post(fb_url("casa/eventos"),
                      data=json.dumps({"evento": eventos_fb[0], "ts": {".sv": "timestamp"}}))
    r.close()
    eventos_fb.pop(0)


def firebase_comandos():
    # En casa/comandos puedes escribir: puerta=true, garaje_salir=true,
    # luz_patio="auto"|"on"|"off", luz_hab="auto"|"on"|"off"
    global pedir_puerta_web, pedir_salida, modo_patio, modo_hab
    r = requests.get(fb_url("casa/comandos"))
    try:
        cmd = r.json()
    finally:
        r.close()
    if not isinstance(cmd, dict):
        return
    reset = {}
    if cmd.get("puerta") is True:
        pedir_puerta_web = True
        reset["puerta"] = False
    if cmd.get("garaje_salir") is True:
        pedir_salida = True
        reset["garaje_salir"] = False
    if cmd.get("luz_patio") in ("auto", "on", "off"):
        modo_patio = cmd["luz_patio"]
    if cmd.get("luz_hab") in ("auto", "on", "off"):
        modo_hab = cmd["luz_hab"]
    if reset:
        r = requests.patch(fb_url("casa/comandos"), data=json.dumps(reset))
        r.close()


def firebase_tick(ahora):
    # Hace como mucho UNA petición por vuelta del bucle, y solo si nadie
    # está tecleando la clave (cada petición HTTPS tarda 1 a 2 s)
    global t_fb_pub, t_fb_cmd, fb_pausa_hasta
    if not USAR_FIREBASE or not wlan.isconnected():
        return
    if boton_actual != 0 or intento:
        return
    if ticks_diff(ahora, fb_pausa_hasta) < 0:
        return
    try:
        if ticks_diff(ahora, t_fb_cmd) >= FB_COMANDOS_MS:
            t_fb_cmd = ahora
            gc.collect()
            firebase_comandos()
        elif ticks_diff(ahora, t_fb_pub) >= FB_PUBLICAR_MS:
            t_fb_pub = ahora
            gc.collect()
            firebase_publicar()
        elif eventos_fb:
            gc.collect()
            firebase_eventos()
    except Exception as e:
        print("Firebase error:", e)
        fb_pausa_hasta = ticks_add(ahora, 30000)   # pausa 30 s y vuelve a intentar

# ==========================================
# 3. VARIABLES DE ESTADO Y TEMPORIZADORES
# ==========================================

mover_servo(servo_puerta, ANG_CERRADO)
mover_servo(servo_garaje, ANG_CERRADO)
luces_patio.value(0)
luces_hab.value(0)

# Eventos
eventos = []
eventos_fb = []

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
pedir_puerta_web = False

# Garaje: CERRADA, ENTRANDO, SALIENDO, ESPERA
# auto_adentro es un estado que el programa lleva (no hay sensor que lo confirme)
estado_garaje = "CERRADA"
t_apertura = 0
t_espera = 0
t_lectura_garaje = 0
t_ultimo_cierre = ticks_add(ticks_ms(), -COOLDOWN_MS)
auto_adentro = False
cnt_cerca = 0
cnt_lejos = 0

# Luces: modo "auto" (según el LDR), "on" u "off" (manual desde la web)
es_de_noche = False
cnt_ldr = 0
t_ldr = 0
modo_patio = "auto"
modo_hab = "auto"
patio_on = False
hab_on = False

# Clima / LCD
temp = 0
hum = 0
t_clima = 0
texto_fila0_anterior = ""
texto_fila1_anterior = ""

# Web y WiFi
fallos_web = 0
t_fallo_web = 0
t_wifi = ticks_ms()
red_idx = 0
t_fb_pub = 0
t_fb_cmd = 0
fb_pausa_hasta = 0

print("Sistema Domótico Unificado Iniciado...")

# Conexión WiFi inicial
escribir_fila(0, "Conectando WiFi")
if conectar_wifi():
    ip = wlan.ifconfig()[0]
    print("WiFi conectado. Abre en el navegador: http://" + ip)
    escribir_fila(0, "WiFi conectado")
    escribir_fila(1, ip)
    sleep_ms(4000)
else:
    print("Sin WiFi: el sistema funciona solo en modo local")
    escribir_fila(0, "Sin WiFi (local)")
    escribir_fila(1, "")
    sleep_ms(2000)
texto_fila0_anterior = ""
texto_fila1_anterior = ""

# Servidor web (no bloqueante)
servidor = socket.socket()
try:
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
except OSError:
    pass
servidor.bind(("0.0.0.0", PUERTO_WEB))
servidor.listen(2)
servidor.setblocking(False)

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
            # Se presionó un botón
            boton_actual = b
            t_press = ahora
            salida_disparada = False
        elif b == 0:
            # Se soltó: recién ahora cuenta como dígito (si no fue pulsación larga)
            if not salida_disparada and not bloqueado:
                t_ultimo_digito = ahora
                mensaje_error_puerta = False
                intento.append(boton_actual)
                print("Clave ingresada:", intento)

                if len(intento) == 3:
                    if intento == CLAVE_CORRECTA:
                        mover_servo(servo_puerta, ANG_ABIERTO)
                        puerta_abierta = True
                        t_puerta = ahora
                        fallos = 0
                        registrar_evento("Puerta abierta con clave")
                    else:
                        mensaje_error_puerta = True
                        t_puerta = ahora
                        fallos += 1
                        registrar_evento("Clave incorrecta en la puerta")
                        if fallos >= MAX_FALLOS:
                            bloqueado = True
                            t_bloqueo = ahora
                            fallos = 0
                            registrar_evento("Clave bloqueada 30 s")
                    intento = []
            boton_actual = 0

    # Pulsación larga del botón de salida -> pide abrir el garaje desde adentro
    if (boton_actual == BOTON_SALIDA and not salida_disparada
            and ticks_diff(ahora, t_press) >= PULSACION_LARGA_MS):
        salida_disparada = True
        pedir_salida = True
        print(">> Salida del garaje solicitada")

    # Puerta abierta desde la web o Firebase
    if pedir_puerta_web:
        pedir_puerta_web = False
        mover_servo(servo_puerta, ANG_ABIERTO)
        puerta_abierta = True
        t_puerta = ahora
        registrar_evento("Puerta abierta de forma remota")

    # Clave a medias sin terminar: se borra
    if intento and ticks_diff(ahora, t_ultimo_digito) > INACTIVIDAD_CLAVE_MS:
        intento = []

    # Cerrar puerta, limpiar error y terminar bloqueo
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

        led_libre.value(0 if auto_adentro else 1)
        led_ocupado.value(1 if auto_adentro else 0)

        # Auto frente a la entrada (cerca) o ya no (lejos), con lecturas seguidas
        if dist < DIST_ENTRADA_CM:
            cnt_cerca += 1
            cnt_lejos = 0
        else:
            cnt_cerca = 0
            cnt_lejos += 1

        if estado_garaje == "CERRADA":
            if (cnt_cerca >= 2 and not auto_adentro
                    and ticks_diff(ahora, t_ultimo_cierre) > COOLDOWN_MS):
                print("Garaje: auto detectado (%.1f cm)" % dist)
                abrir_garaje("ENTRANDO")
            elif pedir_salida:
                # Pulsación larga o web: abre siempre (también corrige el estado)
                abrir_garaje("SALIENDO")

        elif estado_garaje == "ENTRANDO":
            # El auto estuvo frente al sensor y ya no está: se asume que entró
            if cnt_lejos >= CONFIRMA_ENTRADA:
                registrar_evento("Auto estacionado en el garaje")
                auto_adentro = True
                estado_garaje = "ESPERA"
                t_espera = ahora
            elif ticks_diff(ahora, t_apertura) > TIMEOUT_APERTURA_MS:
                print("Garaje: el auto no entró, cerrando")
                cerrar_garaje()

        elif estado_garaje == "SALIENDO":
            # Queda abierta un tiempo fijo y luego el garaje pasa a libre
            if ticks_diff(ahora, t_apertura) >= TIEMPO_SALIDA_MS:
                registrar_evento("Garaje libre (el auto salió)")
                auto_adentro = False
                cerrar_garaje()

        pedir_salida = False

    # Cierre con espera (fuera del bloque de 200 ms para más precisión)
    if estado_garaje == "ESPERA" and ticks_diff(ahora, t_espera) >= ESPERA_CIERRE_MS:
        cerrar_garaje()

    # ------------------------------------------
    # TAREA C: LDR (cada 500 ms) y luces
    # ------------------------------------------
    if ticks_diff(ahora, t_ldr) >= 500:
        t_ldr = ahora
        oscuro = (ldr.value() == LDR_OSCURO)
        if oscuro != es_de_noche:
            cnt_ldr += 1
            if cnt_ldr >= 3:          # 3 lecturas iguales (~1,5 s) para cambiar
                es_de_noche = oscuro
                cnt_ldr = 0
                registrar_evento("Anocheció" if es_de_noche else "Amaneció")
        else:
            cnt_ldr = 0

    # Luces: en modo auto siguen al LDR; desde la web pueden forzarse
    patio_on = es_de_noche if modo_patio == "auto" else (modo_patio == "on")
    hab_on = es_de_noche if modo_hab == "auto" else (modo_hab == "on")
    luces_patio.value(1 if patio_on else 0)
    luces_hab.value(1 if hab_on else 0)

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
            pass  # si falla una lectura, mantiene el valor anterior

    # ------------------------------------------
    # TAREA E: WiFi, servidor web y Firebase
    # ------------------------------------------
    wifi_tick(ahora)
    atender_web()
    firebase_tick(ahora)

    # ------------------------------------------
    # TAREA F: Actualización inteligente del LCD
    # ------------------------------------------
    # Fila 0: clima + estado del garaje (L = libre, O = ocupado) -> 15 caracteres
    estado_g = "O" if auto_adentro else "L"
    fila0 = "T:{}C H:{}% G:{}".format(temp, hum, estado_g)
    if fila0 != texto_fila0_anterior:
        escribir_fila(0, fila0)
        texto_fila0_anterior = fila0

    # Fila 1: puerta / clave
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

    sleep_ms(10)
