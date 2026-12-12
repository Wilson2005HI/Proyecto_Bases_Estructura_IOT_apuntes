from machine import Pin
from time import sleep
import network
import socket

# Inicialización de pines (LEDs rojos)
ledRojo1 = Pin(15, Pin.OUT)
ledRojo2 = Pin(0, Pin.OUT)

# Conexión Wi-Fi limpia (red 2.4 GHz)
wifi = network.WLAN(network.STA_IF)
wifi.active(False)
sleep(0.5)
wifi.active(True)
wifi.connect("ROBOTICA", "123456789")

while not wifi.isconnected():
    print("Espere por favor...")
    sleep(0.5)

ip_esp32 = wifi.ifconfig()[0]
print("Conectado! IP del ESP32:", ip_esp32)

# Configuración del servidor Socket TCP
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # Evita error al reiniciar rápido
s.bind(("0.0.0.0", 2026))
s.listen(5)
print("Esperando conexiones en el puerto 2026...")

continuar1 = True
while continuar1:
    sc, addr = s.accept()
    print("Se conecto:", addr)
    continuar2 = True
    while continuar2:
        mensaje = sc.recv(1024)
        texto = mensaje.decode("utf-8").strip()
        
        if not texto:
            continuar2 = False
        elif texto == "bye":
            continuar1 = False
            continuar2 = False
        else:
            print("Comando recibido:", texto)
            if texto == "RojoOn":
                ledRojo1.on()
                ledRojo2.on()
            elif texto == "RojoOff":
                ledRojo1.off()
                ledRojo2.off()
    sc.close()

s.close()
print("Servidor cerrado.")


#import socket

#IP_ESP32 = "192.168.0.15"  # Reemplaza con la IP real de tu ESP32
#PUERTO = 2026

#cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
#cliente.connect((IP_ESP32, PUERTO))
#print("Conectado al ESP32. Comandos: RojoOn, RojoOff, bye")

#while True:
    #comando = input("Escribe un comando: ")
    #cliente.send(comando.encode("utf-8"))
    #if comando == "bye":
        #break

#cliente.close()