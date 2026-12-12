from machine import Pin
from time import sleep

# SEMAFORO 1
led_rojo_1 = Pin(18, Pin.OUT) 
led_amarillo_1 = Pin(17, Pin.OUT) 
led_verde_1 = Pin(4, Pin.OUT) 

# SEMAFORO 2
led_rojo_2 = Pin(5, Pin.OUT) 
led_amarillo_2 = Pin(16, Pin.OUT) 
led_verde_2 = Pin(0, Pin.OUT) 

# Apagar todos los LEDs al iniciar por seguridad
led_rojo_1.off()
led_amarillo_1.off()
led_verde_1.off()
led_rojo_2.off()
led_amarillo_2.off()
led_verde_2.off()

while True:
    
    # FASE ROJA: Ambos semáforos en ROJO
    led_amarillo_1.off() # Aseguramos apagar el amarillo
    led_amarillo_2.off()
    led_rojo_1.on()
    led_rojo_2.on()
    
    sleep(5) # Espera 
    
    # FASE VERDE: Ambos semáforos en VERDE
    led_rojo_1.off() # Apagamos el rojo
    led_rojo_2.off()
    led_verde_1.on()
    led_verde_2.on()
    
    sleep(5) # Espera 
    
    # FASE AMARILLA: Ambos semáforos en AMARILLO
    led_verde_1.off() # Apagamos el verde
    led_verde_2.off()
    led_amarillo_1.on()
    led_amarillo_2.on()
    
    sleep(2) # Espera 
    
    # El bucle vuelve al inicio, apagando el amarillo y encendiendo el rojo