from machine import Pin, SoftI2C
from lcd_api import LcdApi #son generadas por el dispositivo
from i2c_lcd import I2cLcd #son generadas por el dispositivo
from time import sleep

i2c = SoftI2C(scl = Pin(22), sda = Pin(21), freq = 10000)
lcd = I2cLcd(i2c, 0x27, 2, 16) # i2c , address, filas , columnas

lcd.clear()

while True:
    
    lcd.move_to(0,1)
    lcd.putstr("Puerta: Cerrada") #Acceso Permitido
    lcd.move_to(3,2)
    lcd.putstr(" T:22C G:LIB")
    sleep(3)
    lcd.clear()
    sleep(3)
  

