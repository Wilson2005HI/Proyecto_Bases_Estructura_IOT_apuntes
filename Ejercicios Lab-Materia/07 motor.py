from machine import Pin
from time import sleep

#inicializando pulsadores
pulRojo = Pin(34, Pin.IN)
pulVerde = Pin(32, Pin.IN)

#motor
motorI = Pin(12, Pin.OUT)
motorD = Pin(14, Pin.OUT)

#reseteando
pulRojo.value() == 0
pulVerde.value() == 0



while True:
    
    #verificando pulsador Rojo
    if pulRojo.value() == 1:
        motorI.on()
        motorD.off()
        pulVerde.value() == 0
    else:
        motorI.off()
        motorD.off()
        
    #verificando pulsador Verde
    if pulVerde.value() == 1:
        motorI.off()
        motorD.on()
        pulRojo.value() == 0
    else:
        motorI.off()
        motorD.off()



