import time
import board
import busio
from adafruit_ssd1306 import SSD1306_I2C
from PIL import Image, ImageDraw, ImageFont
import RPi.GPIO as GPIO

# --- DONANIM AYARLARI ---
# Ekran Boyutları (Seninki muhtemelen 128x64'tür)
WIDTH = 128
HEIGHT = 64

# Pinler
TRIG = 23
ECHO = 24
LED = 17
BUZZER = 27

# --- GPIO KURULUMU ---
GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)
GPIO.setup(TRIG, GPIO.OUT)
GPIO.setup(ECHO, GPIO.IN)
GPIO.setup(LED, GPIO.OUT)
GPIO.setup(BUZZER, GPIO.OUT)

# --- OLED KURULUMU ---
i2c = busio.I2C(board.SCL, board.SDA)
try:
    oled = SSD1306_I2C(WIDTH, HEIGHT, i2c, addr=0x3c)
except ValueError:
    print("OLED Ekran bulunamadi! Baglantilari kontrol et.")
    exit()

# Ekranı temizle
oled.fill(0)
oled.show()

# Çizim nesneleri oluştur (Tuval gibi düşün)
image = Image.new("1", (oled.width, oled.height))
draw = ImageDraw.Draw(image)

# Varsayılan fontu yükle
font = ImageFont.load_default()

def mesafe_olc():
    # Sensöre tetik ver
    GPIO.output(TRIG, False)
    time.sleep(0.05)
    
    GPIO.output(TRIG, True)
    time.sleep(0.00001)
    GPIO.output(TRIG, False)

    pulse_start = time.time()
    pulse_end = time.time()
    
    timeout = time.time()
    while GPIO.input(ECHO) == 0:
        pulse_start = time.time()
        if time.time() - timeout > 1: return 999 

    while GPIO.input(ECHO) == 1:
        pulse_end = time.time()
        if time.time() - pulse_start > 1: return 999

    sure = pulse_end - pulse_start
    mesafe = sure * 17150
    return round(mesafe, 1)

print("OLED Alarm Sistemi Baslatildi...")

try:
    while True:
        dist = mesafe_olc()
        print(f"Mesafe: {dist} cm")

        # --- EKRANA ÇİZİM KISMI ---
        # 1. Siyah kutu ile ekranı temizle (Her döngüde)
        draw.rectangle((0, 0, WIDTH, HEIGHT), outline=0, fill=0)

        # 2. Yazıları hafızaya yaz
        draw.text((0, 0), "AKILLI ALARM", font=font, fill=255)
        draw.text((0, 20), f"Mesafe: {dist} cm", font=font, fill=255)

        # 3. Alarm Durumu Kontrolü
        if dist < 20:
            # Ekrana Uyarı Yaz
            draw.text((0, 40), "!!! TEHLIKE !!!", font=font, fill=255)
            
            # Donanımı Tetikle
            GPIO.output(LED, True)
            GPIO.output(BUZZER, True)
            
            # Ekranı güncelle
            oled.image(image)
            oled.show()
            
            # Kesik ses efekti
            time.sleep(0.1)
            GPIO.output(BUZZER, False)
            time.sleep(0.1)
        else:
            # Güvenli Durum
            draw.text((0, 40), "Durum: Guvenli", font=font, fill=255)
            
            GPIO.output(LED, False)
            GPIO.output(BUZZER, False)
            
            # Ekranı güncelle
            oled.image(image)
            oled.show()
            time.sleep(0.1)

except KeyboardInterrupt:
    print("\nKapatiliyor...")
    oled.fill(0) # Ekranı temizle
    oled.show()
    GPIO.cleanup()