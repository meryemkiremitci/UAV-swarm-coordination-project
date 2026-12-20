# config.py
# Projedeki TÜM ayarlanabilir sayılar burada durur.
# Neden? İleride deney yaparken (drone sayısı, hız, menzil...) tek bir yerden
# değiştirmek isteyeceğiz. Kodun içine gömülü sayılar ("sihirli sayılar")
# hem bulunması zor hem de unutulması kolay olur.

# --- Pencere ---
GENISLIK = 1000          # pencere genişliği (piksel)
YUKSEKLIK = 700          # pencere yüksekliği (piksel)
FPS = 60                 # saniyede kaç kare çizilecek

# --- Zaman ---
# Simülasyon zamanı küçük adımlarla ilerler. Her adım dt saniye sürer.
# FPS = 60 ise her kare 1/60 ≈ 0.0167 saniyelik bir zaman dilimidir.
DT = 1.0 / FPS

# --- Drone ---
# Şimdilik 1 piksel = 1 metre kabul ediyoruz.
MAX_HIZ = 120.0          # drone'un en yüksek hızı (piksel/saniye ≈ metre/saniye)
DRONE_YARICAP = 10       # ekranda çizilen dairenin yarıçapı (sadece görsel)

# --- Renkler (R, G, B) ---
ARKAPLAN = (20, 24, 32)
DRONE_RENGI = (80, 180, 255)
HEDEF_RENGI = (255, 190, 60)
CIZGI_RENGI = (90, 90, 110)
YAZI_RENGI = (220, 220, 220)
