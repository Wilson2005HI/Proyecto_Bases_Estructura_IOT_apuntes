# Datos privados del proyecto. NO subas este archivo a GitHub.

# El ESP32 solo se conecta a redes de 2.4 GHz. Prueba en este orden.
REDES = [
    ("POCO X7 Pro", "poco1234"),
    ("Darkjuwar", "THE WALKING DEAD2"),
]

# Clave que pide la página web para abrir la puerta, el garaje o cambiar luces.
# Cámbiala por una tuya.
CLAVE_WEB = "1234"

# Firebase (opcional). Pon True solo cuando tengas tu base de datos creada.
USAR_FIREBASE = False
FIREBASE_URL = "https://conectar-esp32-leds-default-rtdb.firebaseio.com"
FIREBASE_AUTH = ""   # secreto de la base de datos; déjalo vacío si usas reglas de prueba
