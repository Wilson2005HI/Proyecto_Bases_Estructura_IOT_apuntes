from machine import Pin
import dht
from time import sleep

# 1. Configuración de pines
ldr_do = Pin(34, Pin.IN)       # Salida digital del módulo LDR (1 = oscuro, 0 = luz)
rele = Pin(23, Pin.OUT)        # Control del módulo relé
sensor_dht = dht.DHT11(Pin(4)) # Sensor de temperatura y humedad

# La mayoría de módulos relé son Activos en Bajo (1 = apagado, 0 = encendido)
rele.value(1)

print("Iniciando prueba de LDR, Relé y DHT11...")

while True:
    # --- Lectura del LDR y control del Foco ---
    oscuro = ldr_do.value()
    
    if oscuro == 1:
        rele.value(1)  # Enciende el relé (foco ON)
        estado_foco = "ENCENDIDO (Noche)"
    else:
        rele.value(0)  # Apaga el relé (foco OFF)
        estado_foco = "APAGADO (Dia)"

    # --- Lectura del DHT11 ---
    try:
        sensor_dht.measure()
        temp = sensor_dht.temperature()
        hum = sensor_dht.humidity()
        print(f"Temp: {temp}°C | Hum: {hum}% | LDR: {oscuro} -> Foco: {estado_foco}")
    except OSError:
        print("Error leyendo el DHT11 (revisa cables en GPIO 4)")

    # El DHT11 requiere al menos 2 segundos entre lecturas
    sleep(2)