# drone.py
# Tek bir drone'un durumunu (konum, hız, hedef...) ve davranışını tutan sınıf.
#
# ÖNEMLİ KURAL (dağıtık mimari):
# Bu sınıfın içindeki kod, SADECE gerçek bir drone'un bilebileceği şeyleri kullanır:
#   - kendi durumu (konum, hız, hedef)
#   - kendi sensörüyle algıladığı komşular (simülatör "komsular" listesiyle verir)
# Tüm drone listesine (dronelar) buradan ASLA erişmeyiz; o "tanrı görüşü" olur.

import numpy as np

import config as cfg


def hizi_sinirla(hiz, maksimum):
    """Hız vektörünün yönünü koruyup büyüklüğünü 'maksimum' ile sınırlar.
    Örnek: (300, 400) -> büyüklüğü 500. Maksimum 120 ise -> (72, 96), büyüklüğü 120."""
    buyukluk = np.linalg.norm(hiz)
    if buyukluk > maksimum:
        return hiz / buyukluk * maksimum
    return hiz


class Drone:
    def __init__(self, drone_id, konum):
        # --- Kimlik ---
        self.id = drone_id
        self.renk = cfg.DRONE_RENKLERI[drone_id % len(cfg.DRONE_RENKLERI)]

        # --- Durum ---
        self.konum = np.array(konum, dtype=float)
        self.hiz = np.zeros(2)
        self.hedef = self.konum.copy()     # başta hedef = kendi konumu, yani duruyor

        # Son karar anında algıladığı komşular (sadece çizim/hata ayıklama için saklıyoruz)
        self.son_komsular = []

    # ------------------------------------------------------------------
    def hedef_ata(self, yeni_hedef):
        self.hedef = np.array(yeni_hedef, dtype=float)

    def hedefe_mesafe(self):
        return np.linalg.norm(self.hedef - self.konum)

    def vardi_mi(self):
        return self.hedefe_mesafe() <= cfg.VARIS_ESIGI

    # ------------------------------------------------------------------
    def hedef_hizi_hesapla(self):
        """Sadece hedefe gitmek isteseydik hangi hızla giderdik? ("çekim")
        Adım 1-2'deki hizi_hesapla fonksiyonunun aynısı, adı daha açıklayıcı oldu."""
        yon = self.hedef - self.konum        # konumdan hedefe giden vektör
        mesafe = np.linalg.norm(yon)         # hedefe kalan mesafe

        # Bu adımda en fazla bu kadar yol alabiliriz:
        bir_adimda_yol = cfg.MAX_HIZ * cfg.DT

        # ------------------------------------------------------------------
        # BU BLOK NEDEN GEREKLİ? İki ayrı problemi birden çözüyor:
        #
        # 1) HEDEFİ GEÇME / TİTREME (overshoot)
        #    Drone her karede en fazla MAX_HIZ * DT = 120 * (1/60) = 2 m gidebiliyor.
        #    Bu blok olmasaydı drone hedefe 1 m kala yine 2 m atar ve hedefi geçerdi.
        #    Örnek (hedef x = 100):  99 -> 101 -> 99 -> 101 -> ...  (sonsuza kadar)
        #    Drone hedefin etrafında titrer, hız hep 120 görünür, hiç duramaz.
        #
        #    Çözüm: Hedef, tek adımda gidebileceğimizden yakınsa hızı öyle seçeriz ki
        #    bu adımın sonunda TAM hedefe varalım:
        #        konum_yeni = konum + hiz * DT = hedef
        #        =>  hiz * DT = hedef - konum = yon
        #        =>  hiz = yon / DT
        #    Örnek: yon = 1 m  ->  hiz = 1 / (1/60) = 60 m/s  ->  bu adımda tam 1 m gider.
        #    Bu satıra sadece mesafe <= MAX_HIZ * DT iken geldiğimiz için,
        #    hesaplanan hız hiçbir zaman MAX_HIZ'ı aşmaz (fiziksel olarak mümkün).
        #
        # 2) SIFIRA BÖLME (0 / 0 -> nan)
        #    Drone tam hedefteyken mesafe = 0 olur (program açılırken de böyle).
        #    Bu blok olmasaydı aşağıdaki "yon / mesafe" satırı (0,0) / 0 hesaplardı.
        #    NumPy sonuca nan ("sayı değil") yazar; nan ile yapılan her işlem yine
        #    nan olduğu için konum kalıcı olarak (nan, nan) olur ve drone ekrandan kaybolur.
        #    mesafe = 0 iken "0 <= 2" koşulu doğru olduğu için bu blok çalışır,
        #    (0,0) / DT = (0,0) döner ve bölme satırına hiç gelinmez.
        # ------------------------------------------------------------------
        if mesafe <= bir_adimda_yol:
            return yon / cfg.DT

        # Yönü birim vektöre çevir (uzunluğu 1 olan vektör), sonra istenen hızla çarp.
        birim_yon = yon / mesafe
        return birim_yon * cfg.MAX_HIZ

    # ------------------------------------------------------------------
    def itme_hizi_hesapla(self, komsular):
        """Yakındaki komşulardan uzaklaşmak için gereken hız ("itme").
        komsular: [(komsu_id, komsu_konum), ...]  -- simülatörün verdiği algılama listesi.

        Yapay potansiyel alan fikri: her komşu bizi kendinden UZAĞA iter.
        - Komşu ITME_MENZILI'nden uzaktaysa: itme yok (0).
        - Yaklaştıkça itme doğrusal olarak artar.
        - Komşu dibimizdeyken (mesafe -> 0): itme = ITME_KAZANCI * MAX_HIZ.
        Birden fazla komşu varsa itmeler vektörel olarak TOPLANIR."""
        toplam_itme = np.zeros(2)

        for komsu_id, komsu_konum in komsular:
            fark = self.konum - komsu_konum          # komşudan BİZE doğru vektör (kaçış yönü)
            mesafe = np.linalg.norm(fark)

            if mesafe >= cfg.ITME_MENZILI:
                continue                             # bu komşu itmeyecek kadar uzak

            # --- Sıfıra bölme koruması ---
            # İki drone TAM AYNI noktadaysa fark = (0,0), yönü tanımsız (0/0 -> nan).
            # Bu, Adım 2'de hepsini aynı noktaya tıklayınca oluşan durum.
            # Çözüm: id'lere göre belirli (deterministik) bir kaçış yönü seç.
            # İki drone'un id'leri farklı olduğu için farklı yönlere kaçarlar.
            if mesafe < 1e-9:
                aci = (self.id - komsu_id) * 2.399   # ~137.5 derece; yönler iyi dağılsın diye
                birim_kacis = np.array([np.cos(aci), np.sin(aci)])
            else:
                birim_kacis = fark / mesafe

            # Şiddet: menzil sınırında 0, dibinde 1
            # Örnek: ITME_MENZILI = 60, mesafe = 45 -> (60-45)/60 = 0.25
            #                           mesafe = 15 -> (60-15)/60 = 0.75
            siddet = (cfg.ITME_MENZILI - mesafe) / cfg.ITME_MENZILI

            toplam_itme += birim_kacis * siddet * cfg.ITME_KAZANCI * cfg.MAX_HIZ

        return toplam_itme

    # ------------------------------------------------------------------
    # İKİ AŞAMALI GÜNCELLEME
    # 1. aşama (karar_ver): Bütün drone'lar AYNI ANIN fotoğrafına bakarak hızını seçer.
    #                       Bu sırada kimse hareket etmez.
    # 2. aşama (hareket_et): Herkes seçtiği hızla hareket eder.
    # Böylece drone'ların hangi sırayla işlendiği sonucu değiştirmez.
    # ------------------------------------------------------------------
    def karar_ver(self, komsular):
        self.son_komsular = komsular

        cekim = self.hedef_hizi_hesapla()            # hedefe gitme isteği
        itme = self.itme_hizi_hesapla(komsular)      # komşulardan kaçma isteği

        # İki isteği topla. Toplam MAX_HIZ'ı aşabilir (ör. 120 + 100), bu yüzden sınırla:
        # Gerçek bir drone ne kadar "istese" de motorunun izin verdiğinden hızlı gidemez.
        self.hiz = hizi_sinirla(cekim + itme, cfg.MAX_HIZ)

    def hareket_et(self, dt):
        self.konum = self.konum + self.hiz * dt      # yol = hız × zaman (Euler)
