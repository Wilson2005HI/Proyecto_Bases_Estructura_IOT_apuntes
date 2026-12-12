from machine import Pin, PWM
from time import sleep

miServo = PWM(Pin(12))
miServo.freq(50)

while True:
    miServo.duty_ns(500000)   # 0°
    sleep(2)    
    miServo.duty_ns(1500000)  # 90°
    sleep(2)