from machine import Pin, ADC
from time import sleep
potenciometro = ADC(Pin(33))

potenciometro.atten(ADC.ATTN_11DB)


while True:
    # 10 bits
    # 11111111 = 255
    # esp32 111111111111 = 4095
    # VALOR POTENCIOMETRO
    valorLeidoPot = potenciometro.read()
    valorConvertidoPot=(valorLeidoPot * 100)//4095

    print('Pot=', valorConvertidoPot)
    sleep(0.3)