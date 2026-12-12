from machine import Pin, time_pulse_us
from time import sleep, sleep_us

# Pines del sensor ultrasónico HY-SRF05
pinTrigger = Pin(13, Pin.OUT)
pinEcho = Pin(14, Pin.IN)

# Pines de los LEDs indicadores (semáforo de plaza)
ledVerde = Pin(15, Pin.OUT)     # Plaza libre
ledAmarillo = Pin(4, Pin.OUT)   # Auto acercándose / maniobrando
ledRojo = Pin(17, Pin.OUT)      # Plaza ocupada / alto

# Umbrales en centímetros (ajusta estos valores al tamaño de tu maqueta)
DIST_OCUPADO = 8      # Menos de 8 cm: el auto ya está estacionado
DIST_PRECAUCION = 20  # Entre 8 cm y 20 cm: el auto está entrando

# Estado inicial apagado
pinTrigger.off()
ledVerde.off()
ledAmarillo.off()
ledRojo.off()
sleep(0.1)

estado_anterior = ""

while True:
    # 1. Enviar pulso de disparo
    pinTrigger.off()
    sleep_us(4)
    pinTrigger.on()
    sleep_us(10)
    pinTrigger.off()

    # 2. Leer eco (timeout de 30000 us)
    duracion = time_pulse_us(pinEcho, 1, 30000)

    # Si no hay rebote (espacio totalmente despejado), asumir libre
    if duracion <= 0:
        distancia = 999
    else:
        distancia = int((duracion * 0.0343) / 2)

    # 3. Lógica del estacionamiento
    if distancia <= DIST_OCUPADO:
        # OCUPADO / ALTO: Solo LED Rojo
        ledVerde.value(0)
        ledAmarillo.value(0)
        ledRojo.value(1)
        estado = f"OCUPADO ({distancia} cm) - ALTO"

    elif distancia <= DIST_PRECAUCION:
        # ACERCÁNDOSE: Solo LED Amarillo
        ledVerde.value(0)
        ledAmarillo.value(1)
        ledRojo.value(0)
        estado = f"ACERCÁNDOSE ({distancia} cm) - PRECAUCIÓN"

    else:
        # LIBRE: Solo LED Verde
        ledVerde.value(1)
        ledAmarillo.value(0)
        ledRojo.value(0)
        estado = "LIBRE - ESPACIO DISPONIBLE"

    # Imprimir en consola para monitorear en Thonny
    print(estado)
    sleep(0.2)