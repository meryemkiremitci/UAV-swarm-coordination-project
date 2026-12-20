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

# --- Sürü ---
N_DRONE = 20            # simülasyondaki drone sayısı (deneylerde değiştireceğiz)

# Rastgele sayı üretecinin başlangıç değeri (tohum).
# Aynı SEED ile program her çalıştığında AYNI rastgele hedefler üretilir.
# Deney yaparken bu çok önemli: iki yöntemi karşılaştırırken
# ikisinin de aynı başlangıç koşullarında çalıştığından emin olmak isteriz.
SEED = 42

# --- Drone ---
# Şimdilik 1 piksel = 1 metre kabul ediyoruz.
MAX_HIZ = 120.0          # drone'un en yüksek hızı (piksel/saniye ≈ metre/saniye)
DRONE_YARICAP = 10       # ekranda çizilen dairenin yarıçapı (sadece görsel)

# Hedefe bu mesafeden daha yakınsa "vardım" kabul edilir (kabul yarıçapı).
# Bizim hareket modelimiz zaten tam hedefe oturuyor, ama ondalıklı sayılarda
# küçük yuvarlama hataları olabileceği için "tam eşit mi?" yerine
# "yeterince yakın mı?" diye sormak daha güvenli.
VARIS_ESIGI = 0.5

# Rastgele hedefler pencere kenarına bu kadar yaklaşmasın (drone yarım çizilmesin).
KENAR_BOSLUGU = 40

# --- Algılama ve çarpışma önleme (Adım 3) ---
# Drone'un kendi sensörüyle (kamera/radar) etrafındaki drone'ları görebildiği mesafe.
# Simülatör, her drone'a SADECE bu mesafe içindeki komşuları bildirir.
ALGILAMA_MENZILI = 100.0

# İki drone'un merkezleri arasında olmasını istediğimiz en küçük mesafe.
# Bunun altına düşülürse "güvenlik ihlali" sayılır (metrik olarak ölçüyoruz).
GUVENLIK_MESAFESI = 30.0

# İtme kuvvetinin devreye girdiği mesafe. Bundan uzaktaki komşular hiç itmez.
# Algılama menzilinden büyük olamaz: görmediğin drone'dan kaçamazsın.
ITME_MENZILI = 60.0

# İtmenin ne kadar güçlü olduğu. 1.0 = komşu dibindeyken itme hızı MAX_HIZ olur.
# Büyütürsen drone'lar birbirinden daha çok kaçar ama hedefe varmakta zorlanır.
ITME_KAZANCI = 4.0

# Ekranda yardımcı çizimler (algılama halkaları, komşu çizgileri) açık mı?
# Çalışırken G tuşuyla açıp kapatabilirsin.
YARDIMCI_CIZIM = False

# --- Renkler (R, G, B) ---
ARKAPLAN = (20, 24, 32)
# Her drone'a sırayla bir renk verilir. Drone sayısı renk sayısından fazlaysa
# renkler baştan tekrar eder (bkz. drone.py -> id % len(DRONE_RENKLERI)).
DRONE_RENKLERI = [
    (80, 180, 255),   # mavi
    (255, 120, 120),  # kırmızı
    (120, 220, 120),  # yeşil
    (255, 200, 80),   # sarı
    (200, 130, 255),  # mor
    (90, 220, 220),   # turkuaz
    (255, 160, 220),  # pembe
    (200, 200, 200),  # gri
]
CIZGI_RENGI = (90, 90, 110)
UYARI_RENGI = (255, 80, 80)
YARDIMCI_RENK = (55, 60, 75)
YAZI_RENGI = (220, 220, 220)
