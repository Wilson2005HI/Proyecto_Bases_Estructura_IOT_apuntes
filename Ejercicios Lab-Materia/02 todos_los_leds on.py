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

while True:
    led_azul_2.off()
    led_rojo_1.on()
    sleep(1)
    
    led_rojo_1.off()
    led_rojo_2.on()
    sleep(1)
    
    led_rojo_2.off()
    led_amarillo_1.on()
    sleep(1)
    
    led_amarillo_1.off()
    led_amarillo_2.on()
    sleep(1)

    led_amarillo_2.off()
    led_verde_1.on()
    sleep(1)
    
    led_verde_1.off()
    led_verde_2.on()
    sleep(1)
    
    led_verde_2.off()
    led_azul_1.on()
    sleep(1)
    
    led_azul_1.off()
    led_azul_2.on()
    sleep(1)
    
#from machine import Pin
#from time import sleep

# Definimos los pines en el orden exacto en el que queremos que se enciendan
#pines = [18, 5, 17, 16, 4, 0, 2, 15]

# Creamos una lista de objetos Pin ya configurados como salidas
#leds = [Pin(p, Pin.OUT) for p in pines]

# Apagado de seguridad para todos los LEDs usando un bucle
#for led in leds:
 #   led.off()

# Bucle principal
#while True:
 #   for led in leds:
  #      led.on()    # Enciende el LED actual
   #     sleep(2)    # Espera 2 segundos
    #    led.off()   # Lo apaga antes de pasar al siguiente en la lista
    
