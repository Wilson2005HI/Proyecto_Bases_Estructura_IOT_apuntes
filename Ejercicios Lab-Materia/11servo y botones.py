from machine import Pin, PWM
from time import sleep

#inicializando pulsadores
pulRojo = Pin(34, Pin.IN)
pulAmarillo = Pin(35, Pin.IN)
pulVerde = Pin(32, Pin.IN)



miServo = PWM(Pin(12))
miServo.freq(50)
while True:
    if pulRojo.value() == 1:
        miServo.duty_ns(550000) # 0º
    if pulAmarillo.value() == 1:
        miServo.duty_ns(1500000) # 90º
    if pulVerde.value() == 1:
        miServo.duty_ns(2500000) # 180º
    
    