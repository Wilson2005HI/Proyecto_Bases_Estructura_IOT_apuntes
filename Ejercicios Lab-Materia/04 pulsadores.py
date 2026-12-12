from machine import Pin
from time import sleep

#todos los leds encendidos uno por uno

#LEDS

led_rojo_1 = Pin(18, Pin.OUT)
led_rojo_2 = Pin(5, Pin.OUT) 
led_amarillo_1 = Pin(17, Pin.OUT)
led_amarillo_2 = Pin(16, Pin.OUT) 
led_verde_1 = Pin(4, Pin.OUT) 
led_verde_2 = Pin(0, Pin.OUT)
led_azul_1 = Pin(2, Pin.OUT)
led_azul_2 = Pin(15, Pin.OUT)

# apagado de seguridad

led_rojo_1.off()
led_rojo_2.off()
led_amarillo_1.off()
led_amarillo_2.off()
led_verde_1.off()
led_verde_2.off()
led_azul_1.off()
led_azul_2.off()

#inicializando pulsadores
pulRojo = Pin(34, Pin.IN)
pulAmarillo = Pin(35, Pin.IN)
pulVerde = Pin(32, Pin.IN)

#BUCLE INFINITO
while True:
    #verificando pulsador Rojo
    if pulRojo.value() == 0:
        led_rojo_1.on()
        led_rojo_2.on()
    else:
        led_rojo_1.off()
        led_rojo_2.off()
        
    #verificando pulsador Amarillo
    if pulAmarillo.value() == 0:
        led_amarillo_1.on()
        led_amarillo_2.on()
    else:
        led_amarillo_1.off()
        led_amarillo_2.off()
        
    #verificando pulsador Verde
    if pulVerde.value() == 0:
        led_verde_1.on()
        led_verde_2.on()
    else:
        led_verde_1.off()
        led_verde_2.off()