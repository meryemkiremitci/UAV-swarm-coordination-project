# drone.py
# Tek bir drone'un durumunu (konum, hız, hedef...) ve davranışını tutan sınıf.
#
# Neden sınıf?
# Adım 1'de konum, hız, hedef ayrı ayrı değişkenlerdi. 5 drone olunca
# konum1, konum2, ... diye 15 değişken olurdu. Bunun yerine "bir drone neye
# sahiptir ve ne yapar" sorusunu tek bir kalıpta (sınıf) tanımlıyoruz,
# sonra bu kalıptan istediğimiz kadar drone (nesne) üretiyoruz.

import numpy as np

import config as cfg


class Drone:
    def __init__(self, drone_id, konum):
        # --- Kimlik ---
        self.id = drone_id
        self.renk = cfg.DRONE_RENKLERI[drone_id % len(cfg.DRONE_RENKLERI)]

        # --- Durum ---
        # np.array(..., dtype=float) ile her drone kendi BAĞIMSIZ dizisini alır.
        # (Dışarıdan gelen diziyi doğrudan saklasaydık, onu başka yerde
        #  değiştirmek bu drone'un konumunu da değiştirebilirdi.)
        self.konum = np.array(konum, dtype=float)
        self.hiz = np.zeros(2)
        self.hedef = self.konum.copy()     # başta hedef = kendi konumu, yani duruyor

    # ------------------------------------------------------------------
    def hedef_ata(self, yeni_hedef):
        self.hedef = np.array(yeni_hedef, dtype=float)

    def hedefe_mesafe(self):
        return np.linalg.norm(self.hedef - self.konum)

    def vardi_mi(self):
        return self.hedefe_mesafe() <= cfg.VARIS_ESIGI

    # ------------------------------------------------------------------
    def hizi_hesapla(self):
        """Bu adımda hangi hızla (yön + büyüklük) hareket edileceğini döndürür.
        Adım 1'deki fonksiyonun aynısı; sadece konum/hedef artık self'ten geliyor."""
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
    def guncelle(self, dt):
        """Bir zaman adımı ilerlet: önce karar ver (hız), sonra hareket et (konum)."""
        self.hiz = self.hizi_hesapla()
        self.konum = self.konum + self.hiz * dt    # yol = hız × zaman (Euler)
