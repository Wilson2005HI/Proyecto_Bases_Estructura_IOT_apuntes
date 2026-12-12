from machine import Pin
from time import sleep
import network
import socket

ledRojo1 = Pin(15, Pin.OUT)

# Conexión al router
wifi = network.WLAN(network.STA_IF)
wifi.active(False)  # Apaga cualquier estado previo bloqueado
sleep(0.5)
wifi.active(True)   # Enciende desde cero

# A cualquier router con contraseña
wifi.connect("Darkjuwar", "THE WALKING DEAD2")

# Mientras no esté conectado
while not wifi.isconnected():
    print("Espere un cacho por favor...")
    sleep(0.5)

# Una vez conectado que imprima mi IP (y máscara, gateway, DNS)
print(wifi.ifconfig())

# INICIAMOS EL CAMBIO
so = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  # 1. Corregido "socket"
so.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) # Evita error al reiniciar rápido
so.bind(('', 80))  # 2 y 3. Corregido "bind" y comillas vacías para tomar la IP del DHCP
so.listen(5)

# FUNCION PARA LLENAR LA PAGINA
def pagina_web():
    html = """
    <html>
        <head>
            <meta charset="UTF-8">
        </head>
        <body>
            <center><h1>SERVER WEB ESP32</h1>
                <form>
                <button name="LED" type="submit" value="1">LED ON</button>
                <button name="LED" type="submit" value="0">LED OFF</button>
                </form>
            </center>
        </body>
    </html>
    """  # 4. Corregido value="0" (cero, no letra O)
    return html

while True:
    conn, addr = so.accept()
    print('Conexion', str(addr))
    respuesta = str(conn.recv(1024))  # 5. Convertido a str para poder usar .find()
    led_on = respuesta.find('/?LED=1')
    led_off = respuesta.find('/?LED=0')
    
    if led_on == 6:
        ledRojo1.on()
    if led_off == 6:
        ledRojo1.off()  # 6. Corregido a .off() para apagar el LED
        
    mi_pagina = pagina_web()
    conn.send('HTTP/1.1 200 OK\r\n')           # 7. Corregido "200 OK" sin barra
    conn.send('Content-Type: text/html\r\n')
    conn.send('Connection: close\r\n\r\n')     # 7. Agregada línea en blanco \r\n\r\n
        
    conn.sendall(mi_pagina)                    # 8. Corregido nombre "mi_pagina"
    conn.close()