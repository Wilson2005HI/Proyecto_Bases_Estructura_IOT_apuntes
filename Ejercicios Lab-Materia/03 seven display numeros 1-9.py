# LABORATORIO INF551 - SEVEN DISPLAY
# WILSON HUALLPA IBARRA

#PINES
#   15  0   4  16  17  5   18   19

#NUMEROS
#   1   1   1   1   1   1   0   0 --- cero
#   0   1   1   0   0   0   0   0 --- uno
#   1   1   0   1   1   0   1   0 --- dos
#   1   1   1   1   0   0   1   0 --- tres
#   0   1   1   0   0   1   1   0 --- cuatro
#   1   0   1   1   0   1   1   0 --- cinco
#   1   0   1   1   1   1   1   0 --- seis
#   1   1   1   0   0   0   0   0 --- siete
#   1   1   1   1   1   1   1   0 --- ocho
#   1   1   1   1   0   1   1   0 --- nueve


from machine import Pin
from time import sleep

led_A = Pin(15, Pin.OUT)
led_B = Pin(0, Pin.OUT)
led_C = Pin(4, Pin.OUT)
led_D = Pin(16, Pin.OUT)
led_E = Pin(17, Pin.OUT)
led_F = Pin(5, Pin.OUT)
led_G = Pin(18, Pin.OUT)
led_PT = Pin(19, Pin.OUT)

def numero(a, b, c, d, e, f, g, pt):
    led_A.value(a)
    led_B.value(b)
    led_C.value(c)
    led_D.value(d)
    led_E.value(e)
    led_F.value(f)
    led_G.value(g)
    led_PT.value(pt)
    sleep(1)

while True:
    numero(1, 1, 1, 1, 1, 1, 0, 0) # 0
    numero(0, 1, 1, 0, 0, 0, 0, 0) # 1
    numero(1, 1, 0, 1, 1, 0, 1, 0) # 2
    numero(1, 1, 1, 1, 0, 0, 1, 0) # 3
    numero(0, 1, 1, 0, 0, 1, 1, 0) # 4
    numero(1, 0, 1, 1, 0, 1, 1, 0) # 5
    numero(1, 0, 1, 1, 1, 1, 1, 0) # 6
    numero(1, 1, 1, 0, 0, 0, 0, 0) # 7
    numero(1, 1, 1, 1, 1, 1, 1, 0) # 8
    numero(1, 1, 1, 1, 0, 1, 1, 0) # 9

    numero(0, 0, 0, 0, 0, 0, 0, 1) # punto
    #sleep(1)
