from machine import Pin
from time import sleep
import socket
import network

# Iniciando LEDs
ledRojo1 = Pin(15, Pin.OUT)
ledRojo2 = Pin(0, Pin.OUT)

# Configurando la red (fuera del while)
wifi = network.WLAN(network.STA_IF)
wifi.active(False)
sleep(0.5)
wifi.active(True)
wifi.connect('Darkjuwar', 'THE WALKING DEAD2')

while not wifi.isconnected():
    print('Espere un cacho por favor...')
    sleep(0.5)

print('IP asignada:-->', wifi.ifconfig()[0])

# Creando socket
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(('', 80))
s.listen(5)

def miPagina():
    if ledRojo1.value() == 1:
        estado_led = "EL LED ESTA ENCENDIDO"
    else:
        estado_led = "EL LED ESTA APAGADO"
    
    web = """<html>
    <head><meta charset="UTF-8"></head>
    <body>
     <center>
     <h2>IoT WEB SERVER</h2>
     <form>
       <button name="LED" type="submit" value="1"> LED ON </button>
       <button name="LED" type="submit" value="0"> LED OFF </button>
     </form>
     <h1>""" + estado_led + """</h1>		
     </center>
    </body>
    </html>"""
    return web

while True:
    conn, addr = s.accept()
    print('Se conecto la IP', str(addr))
    
    respuesta = str(conn.recv(1024))
    
    # Verificando correctamente si la orden llegó en la petición
    if '/?LED=1' in respuesta:
        ledRojo1.on()
        ledRojo2.on()
    elif '/?LED=0' in respuesta:
        ledRojo1.off()
        ledRojo2.off()
    
    # Cargar cabeceras con doble salto de línea y enviar página
    pagina_completa = miPagina()
    conn.send('HTTP/1.1 200 OK\r\n')
    conn.send('Content-Type: text/html\r\n')
    conn.send('Connection: close\r\n\r\n')
    conn.sendall(pagina_completa)
    conn.close()