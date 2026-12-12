#2(FIREBASE)Dado dos valores “IZQ” y  “DER”  mostrar un display de 7 segmentos valores de la A – F
#Con el primer valor a,b,c,d,e,f y en el LCD DERECHA
#Con el segundo pulsador f,e,d,c,b,a y en el LCD IZQUIERDA

#PINES
#   15  0   4  16  17  5   18   19

#NUMEROS
#   1   1   1   1   1   1   0   0 --- cero
#   0   1   1   0   0   0   0   0 --- uno
#   1   1   0   1   1   0   1   0 --- dos
#   1   1   1   1   0   0   1   0 --- tres
#   0   1   1   0   0   1   1   0 --- cuatro
#   1   0   1   1   0   1   1   0 --- cinco
#   1   0   1   1   1   1   1   0 --- seis
#   1   1   1   0   0   0   0   0 --- siete
#   1   1   1   1   1   1   1   0 --- ocho
#   1   1   1   1   0   1   1   0 --- nueve


from machine import Pin, SoftI2C
from time import sleep, sleep_ms
import network
import urequests as req

# --- 1. CONFIGURACIÓN DISPLAY 7 SEGMENTOS ---
led_A = Pin(15, Pin.OUT)
led_B = Pin(0, Pin.OUT)
led_C = Pin(4, Pin.OUT)
led_D = Pin(16, Pin.OUT)
led_E = Pin(17, Pin.OUT)
led_F = Pin(5, Pin.OUT)
led_G = Pin(18, Pin.OUT)
led_PT = Pin(19, Pin.OUT)

def numero(a, b, c, d, e, f, g, pt):
    led_A.value(a)
    led_B.value(b)
    led_C.value(c)
    led_D.value(d)
    led_E.value(e)
    led_F.value(f)
    led_G.value(g)
    led_PT.value(pt)
    sleep(1)

# Tabla de letras A - F (a, b, c, d, e, f, g, pt)
letras = {
    "A": (1, 1, 1, 0, 1, 1, 1, 0),
    "b": (0, 0, 1, 1, 1, 1, 1, 0),
    "C": (1, 0, 0, 1, 1, 1, 0, 0),
    "d": (0, 1, 1, 1, 1, 0, 1, 0),
    "E": (1, 0, 0, 1, 1, 1, 1, 0),
    "F": (1, 0, 0, 0, 1, 1, 1, 0)
}

# --- 2. CONTROLADOR INTEGRADO PARA LCD 16x2 I2C ---
i2c = SoftI2C(scl=Pin(22), sda=Pin(21), freq=100000)
LCD_ADDR = i2c.scan()[0]  # Detecta automáticamente 0x27 o 0x3F

def lcd_enviar(dato, modo):
    alta = modo | (dato & 0xF0) | 0x08
    baja = modo | ((dato << 4) & 0xF0) | 0x08
    for val in (alta, alta | 0x04, alta, baja, baja | 0x04, baja):
        i2c.writeto(LCD_ADDR, bytes([val]))

def lcd_iniciar():
    sleep_ms(20)
    for cmd in (0x33, 0x32, 0x28, 0x0C, 0x06, 0x01):
        lcd_enviar(cmd, 0)
        sleep_ms(5)

def lcd_mostrar(texto):
    lcd_enviar(0x01, 0)  # Limpiar pantalla
    sleep_ms(2)
    lcd_enviar(0x80, 0)  # Cursor fila 1, columna 1
    for char in texto:
        lcd_enviar(ord(char), 1)

lcd_iniciar()
lcd_mostrar("Conectando WiFi")

# --- 3. CONEXIÓN WI-FI Y FIREBASE ---
wf = network.WLAN(network.STA_IF)
wf.active(False)
sleep(0.5)
wf.active(True)
wf.connect("ROBOTICA", "123456789")

while not wf.isconnected():
    print("Conectando...")
    sleep(0.5)

print("Conectado:", wf.ifconfig()[0])
lcd_mostrar("WiFi Conectado")

urlFirebase = "https://conectar-esp32-leds-default-rtdb.firebaseio.com/ESP32.json"

def leerDatos():
    respuesta = req.get(urlFirebase)
    datos_json = respuesta.json()
    respuesta.close()
    return datos_json

# --- 4. BUCLE PRINCIPAL ---
while True:
    try:
        datos = leerDatos()
        valor = datos.get("direccion", "").upper()
        print("Valor en Firebase:", valor)

        if valor == "DER":
            lcd_mostrar("DERECHA")
            for l in ["A", "b", "C", "d", "E", "F"]:
                numero(*letras[l])

        elif valor == "IZQ":
            lcd_mostrar("IZQUIERDA")
            for l in ["F", "E", "d", "C", "b", "A"]:
                numero(*letras[l])

        else:
            lcd_mostrar("ESPERANDO...")
            numero(0, 0, 0, 0, 0, 0, 0, 0)

    except Exception as e:
        print("Error:", e)
        sleep(2)