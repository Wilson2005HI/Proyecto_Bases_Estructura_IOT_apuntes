from machine import Pin, ADC, SoftI2C
from time import sleep

from lcd_api import LcdApi #son generadas por el dispositivo
from i2c_lcd import I2cLcd #son generadas por el dispositivo

# Config del sensor de luz (LDR)
ldr = ADC(Pin(26))
ldr.atten(ADC.ATTN_11DB) # Rango de 0 a 4095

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
    
i2c = SoftI2C(scl = Pin(22), sda = Pin(21), freq = 100000)
lcd = I2cLcd(i2c, 0x27, 2, 16)

while True:
    valor = ldr.read() #valor ldr
    print("luz:", valor)
    sleep(0.6)
    if(valor<30): #mostrar A
        print("A")
        numero(1, 1, 1, 0, 1, 1, 1, 0) # A
        lcd.move_to(0, 0)
        lcd.putstr("A   ")
        
    elif(valor>=30 and valor<35): #mostrar B
        print("B")
        numero(1, 1, 1, 1, 1, 1, 1, 0) # B
        lcd.move_to(0, 0)
        lcd.putstr("B   ")
        
    elif(valor>=35 and valor<40): #mostrar C
        print("C")
        numero(1, 0, 0, 1, 1, 1, 0, 0) # C
        lcd.move_to(0, 0)
        lcd.putstr("C   ")
        
    elif(valor>=40):  #mostrar D
        print("D")
        numero(1, 1, 1, 1, 1, 1, 0, 0) # D
        lcd.move_to(0, 0)
        lcd.putstr("D   ")
       
        