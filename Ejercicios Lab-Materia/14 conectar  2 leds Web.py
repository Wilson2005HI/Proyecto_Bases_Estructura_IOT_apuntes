from machine import Pin
from time import sleep
import network
import urequests as req

ledRojo1 = Pin(15, Pin.OUT)
ledAmarillo1 = Pin(4, Pin.OUT)

wf = network.WLAN(network.STA_IF)
wf.active(False)
sleep(0.5)
wf.active(True)

# 1. Cambia al nombre de tu red Wi-Fi de 2.4 GHz
wf.connect("Darkjuwar", "THE WALKING DEAD2")

while not wf.isconnected():
    print("Espere un cacho por favor...")
    sleep(1)

print("Todo chevere")
print(wf.ifconfig())

# 2. Pega aquí tu URL de Firebase terminada en /ESP32.json
urlFirebase = "https://conectar-esp32-leds-default-rtdb.firebaseio.com/ESP32.json"

def leerDatos():
    respuesta = req.get(urlFirebase)
    datos_json = respuesta.json()
    respuesta.close()  # Libera la memoria RAM tras cada consulta
    return datos_json

while True:
    try:
        datos = leerDatos()
        
        if datos['ledRojo1'] == 0:
            ledRojo1.off()
        elif datos['ledRojo1'] == 1:
            ledRojo1.on()
            
        if datos['ledAmarillo1'] == "OFF":
            ledAmarillo1.off()
        elif datos['ledAmarillo1'] == "ON":
            ledAmarillo1.on()
            
        print("Datos leídos:", datos)
    except Exception as e:
        print("Error al leer Firebase:", e)
        
    print("Esperando 5 segundos...")
    sleep(5)