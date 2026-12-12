#ENCENDER  Y APAGAR FOCO 


from machine import Pin
import time
relay_pin = Pin(15, Pin.OUT)

def encender_bombilla():
    relay_pin.off()  
    print("Bombilla encendida")

def apagar_bombilla():
    relay_pin.on()  
    print("Bombilla apagada")

while True:
    comando = input("Introduce 'on' para encender la bombilla, 'off' para apagarla, o 'exit' para salir: ")
    if comando == 'on':
        apagar_bombilla()
    elif comando == 'off':
        encender_bombilla()
    elif comando == 'exit':
        break
    else:
        print("Comando no válido")