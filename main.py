from machine import Pin, I2C, UART, ADC
from pyb import Timer
import ssd1306
import sh1106
import time

i2c = I2C(2, freq=100000)
uart = UART(3, 115200, bits=8, parity=None, stop=1, rxbuf=256)

#Activate the correct i2c pins
sda = Pin('PB14', Pin.AF_OD, Pin.PULL_UP, alt=Pin.AF4_I2C2)
scl = Pin('PB13', Pin.AF_OD, Pin.PULL_UP, alt=Pin.AF4_I2C2)

#Deinit original i2c pins
Pin('PB10', Pin.IN)
Pin('PB11', Pin.IN)

#Tasteri
next_btn = Pin('PC13', Pin.IN)

#LEDs
led1 = Pin('PA11', Pin.OUT)
led2 = Pin('PB15', Pin.OUT)

#7SEG
mux1 = Pin('PB6', Pin.OUT)
mux2 = Pin('PC7', Pin.OUT)
sa = Pin('PA10', Pin.OUT)
sb = Pin('PA9', Pin.OUT)
sc = Pin('PA8', Pin.OUT)
sd = Pin('PB10', Pin.OUT)
se = Pin('PB5', Pin.OUT)
sf = Pin('PB4', Pin.OUT)
sg = Pin('PB3', Pin.OUT)
segments = [sa, sb, sc, sd, se, sf, sg]
segment_counter = 0

#Buttons
sw1 = Pin('PC9', Pin.IN)
sw2 = Pin('PC8', Pin.IN)

#Pots
pot1 = Pin('PA0', Pin.ANALOG)
pot2 = Pin('PA1', Pin.ANALOG)
adc1 = ADC(pot1)
adc2 = ADC(pot2)

#Buzzer
buzzer = None
timer = Timer(1, freq=10000)
timer.channel(4, Timer.PWM, pulse_width_percent=50)

version = 'no response'
try:
    time.sleep(2)
    uart.read()
    uart.write('AT+GMR\r\n')
    time.sleep(1)
    uart.readline()
    response = uart.readline()
    response_decoded = response.decode('utf-8', 'ignore')

    version = response_decoded.split('AT version:')[1]
    version = version.split('(')[0]
except Exception as e:
    version = 'error'
    print(e)

#Inicializuj ekran
#display = ssd1306.SSD1306_I2C(128, 64, i2c)
display = sh1106.SH1106_I2C(128, 64, i2c, rotate=180)

CHAR_SIZE = 8

korak = 0
last_call = 0

previous_state_sw1 = True

def changeState(argu):
    global korak, last_call
    current_call = time.ticks_ms()
    if current_call - last_call > 300:
        korak += 1
        korak %= 5
    last_call = current_call
    #print(argu)

next_btn.irq(changeState, Pin.IRQ_FALLING)

def clearAll():
    global segments, mux1, led1
    for segment in segments:
            segment.value(True)
    if not buzzer:
        led1.value(False)
    led2.value(False)
    mux1.value(True)
    mux2.value(True)

while True:
    display.fill(0)
    clearAll()
    if korak == 0:
        display.text('Ekran OK', 0, 0)
        display.text(f'WIFI: {version}', 0, 8)
        if version and version != 'error':
            display.text(f'WIFI OK', 0, 16)
        display.text('Plavi taster ->', 0, 56)
    if korak == 1:
        display.text('Crvena D ON', 0, 0)
        display.text('Levi 7SEG ON', 0, 8)
        led1.value(1)
        mux1.value(False)
        
        segments[segment_counter].value(False)
        segment_counter+=1
        segment_counter%=7
        display.text('Plavi taster ->', 0, 56)
    if korak == 2:
        display.text('Plava D ON', 0, 0)
        display.text('Desni 7SEG ON', 0, 8)
        led2.value(1)
        mux2.value(False)
        
        segments[segment_counter].value(False)
        segment_counter+=1
        segment_counter%=7
        display.text('Plavi taster ->', 0, 56)
    if korak == 3:
        display.text('Test tastera', 0, 0)
        if not sw1.value():
            display.text('Levi taster', 0, 8)

        if not sw2.value():
            display.text('Desni taster', 0, 16)

        display.text(f'Test pot', 0, 24)
        display.text(f'Levi pot: {adc1.read_u16()}', 0, 32)
        display.text(f'Desni pot: {adc2.read_u16()}', 0, 40)

        display.text('Plavi taster ->', 0, 56)
    
    if korak == 4:
        display.text('Test zujalice', 0, 0)
        display.text('L taster ON/OFF', 0, 8)
        current_state = sw1.value()

        if not current_state and previous_state_sw1:
            if buzzer:
                led1.init(Pin.OUT)
                led1.value(False)
                buzzer = None
            else:
                led1.init(Pin.ALT, alt=Pin.AF1_TIM1)
                buzzer = True

        display.text('Plavi taster ->', 0, 56)
        previous_state_sw1 = current_state

    display.show()
    time.sleep_ms(10)
