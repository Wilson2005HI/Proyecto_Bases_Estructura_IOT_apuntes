from machine import Pin, PWM
from time import sleep_ms

# Configurar botones con resistencia Pull-Up interna (presionado = 0)
btn1 = Pin(13, Pin.IN, Pin.PULL_UP)
btn2 = Pin(14, Pin.IN, Pin.PULL_UP)
btn3 = Pin(27, Pin.IN, Pin.PULL_UP)

# Configurar Microservo en GPIO 26 a 50 Hz
# naranja - señal
# rojo - vcc
# marron - gnd

servo_puerta = PWM(Pin(26), freq=50)

def mover_servo(angulo):
    # Convierte 0-180 grados al ciclo de trabajo (duty) para ESP32 (0-1023)
    duty = int(26 + (angulo / 180) * 102)
    servo_puerta.duty(duty)

# Iniciar con puerta cerrada (0 grados)
mover_servo(0)
clave_correcta = [1, 3, 2]
intento = []

print("Sistema listo. Ingresa la clave con los 3 botones...")

while True:
    boton_presionado = 0
    
    if btn1.value() == 0:
        boton_presionado = 1
    elif btn2.value() == 0:
        boton_presionado = 2
    elif btn3.value() == 0:
        boton_presionado = 3

    if boton_presionado != 0:
        intento.append(boton_presionado)
        print("Boton:", boton_presionado, "| Secuencia actual:", intento)
        sleep_ms(300)  # Antirrebote para evitar lecturas dobles
        
        # Cuando se presionan 3 botones, verificar clave
        if len(intento) == 3:
            if intento == clave_correcta:
                print(">> ACCESO PERMITIDO: Abriendo puerta...")
                mover_servo(90)   # Abre la puerta
                sleep_ms(3000)    # Espera 3 segundos
                mover_servo(0)    # Cierra la puerta
                print(">> Puerta cerrada.")
            else:
                print(">> CLAVE INCORRECTA. Intenta de nuevo.")
            
            intento = []  # Reiniciar secuencia