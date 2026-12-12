from machine import Pin, PWM, time_pulse_us
from time import sleep_ms, sleep_us

# 1. Configuración de pines
trig = Pin(5, Pin.OUT)
echo = Pin(18, Pin.IN)
tcrt = Pin(19, Pin.IN)      # 0 = detecta objeto/auto encima (ajustar potenciómetro)
led_libre = Pin(32, Pin.OUT)
led_ocupado = Pin(33, Pin.OUT)
servo_garaje = PWM(Pin(25), freq=50)

def mover_garaje(angulo):
    duty = int(26 + (angulo / 180) * 102)
    servo_garaje.duty(duty)

def medir_distancia():
    trig.value(0)
    sleep_us(2)
    trig.value(1)
    sleep_us(10)
    trig.value(0)
    
    # Tiempo máximo de espera 30ms (~5 metros)
    duracion = time_pulse_us(echo, 1, 30000)
    if duracion < 0:
        return 999  # Fuera de rango
    return (duracion * 0.0343) / 2

# Estado inicial: compuerta cerrada (0 grados)
mover_garaje(0)
compuerta_abierta = False

print("Prueba de Garaje iniciada...")

while True:
    dist = medir_distancia()
    auto_adentro = (tcrt.value() == 0)  # Cambia a == 1 si tu módulo invierte la lógica
    
    # Actualizar LEDs según ocupación
    if auto_adentro:
        led_libre.value(0)
        led_ocupado.value(1)
    else:
        led_libre.value(1)
        led_ocupado.value(0)

    # Lógica de apertura: auto afuera acercándose (< 15 cm) y garaje vacío
    if dist < 15 and not auto_adentro and not compuerta_abierta:
        print(f"Auto detectado a {dist:.1f} cm -> Abriendo compuerta...")
        mover_garaje(90)
        compuerta_abierta = True
        sleep_ms(1000)

    # Lógica de cierre: el auto ya entró y pisó el TCRT5000
    elif auto_adentro and compuerta_abierta:
        print("Auto estacionado sobre TCRT5000 -> Cerrando compuerta en 2s...")
        sleep_ms(2000)
        mover_garaje(0)
        compuerta_abierta = False
        print("Compuerta cerrada. Garaje OCUPADO.")

    # Si el auto se retiró después de estar estacionado, abrir para salida
    elif not auto_adentro and dist < 15 and not compuerta_abierta:
        mover_garaje(90)
        compuerta_abierta = True

    print(f"Distancia: {dist:.1f} cm | TCRT5000: {tcrt.value()} | Abierta: {compuerta_abierta}")
    sleep_ms(300)