from machine import Pin, SoftI2C
from lcd_api import LcdApi
from i2c_lcd import I2cLcd
from time import sleep

# 1. Inicializar bus I2C a 100 kHz
i2c = SoftI2C(scl=Pin(22), sda=Pin(21), freq=100000)

# Detectar dirección I2C automáticamente (normalmente 0x27 o 0x3F)
dispositivos = i2c.scan()
if not dispositivos:
    print("Error: No se detecta el LCD. Revisa cables SDA/SCL y 5V.")
else:
    direccion = dispositivos[0]
    print("LCD encontrado en:", hex(direccion))
    
    lcd = I2cLcd(i2c, direccion, 2, 16)
    lcd.clear()

    while True:
        # Fila 0 (arriba): Estado general (16 caracteres exactos)
        lcd.move_to(0, 0)
        lcd.putstr("T:22C H:45% G:LI")
        
        # Fila 1 (abajo): Estado de la puerta (16 caracteres exactos)
        lcd.move_to(0, 1)
        lcd.putstr("Puerta: Cerrada ")
        sleep(3)
        
        # Simulación de cambio de estado sin usar lcd.clear()
        lcd.move_to(0, 0)
        lcd.putstr("T:23C H:44% G:OC")
        lcd.move_to(0, 1)
        lcd.putstr("Acceso Permitido")
        sleep(3)