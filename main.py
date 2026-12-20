# main.py
# ADIM 1: Tek drone, tek hedef.
# Fareyle tıkladığın yere drone gider ve orada durur.

import numpy as np
import pygame

import config as cfg


def hizi_hesapla(konum, hedef):
    """Drone'un bu adımda hangi hızla (yön + büyüklük) hareket etmesi gerektiğini döndürür."""
    yon = hedef - konum                  # konumdan hedefe giden vektör, ör. (300, -40)
    mesafe = np.linalg.norm(yon)         # o vektörün uzunluğu = hedefe kalan mesafe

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


def ciz(ekran, font, konum, hiz, hedef):
    """Her karede ekranı baştan çizer."""
    ekran.fill(cfg.ARKAPLAN)

    # Drone ile hedef arasına ince bir çizgi: drone nereye gidiyor, görelim.
    pygame.draw.line(ekran, cfg.CIZGI_RENGI, konum, hedef, 1)

    # Hedef: küçük bir artı işareti
    hx, hy = hedef
    pygame.draw.line(ekran, cfg.HEDEF_RENGI, (hx - 8, hy), (hx + 8, hy), 2)
    pygame.draw.line(ekran, cfg.HEDEF_RENGI, (hx, hy - 8), (hx, hy + 8), 2)

    # Drone: dolu bir daire
    pygame.draw.circle(ekran, cfg.DRONE_RENGI, konum, cfg.DRONE_YARICAP)

    # Drone'un hız yönünü gösteren kısa bir çubuk (burun gibi düşün)
    hiz_buyuklugu = np.linalg.norm(hiz)
    if hiz_buyuklugu > 0:
        burun = konum + hiz / hiz_buyuklugu * (cfg.DRONE_YARICAP + 8)
        pygame.draw.line(ekran, (255, 255, 255), konum, burun, 2)

    # Bilgi yazıları: hata ayıklarken sayıları görmek çok işe yarar
    mesafe = np.linalg.norm(hedef - konum)
    satirlar = [
        f"Konum: ({konum[0]:.1f}, {konum[1]:.1f})",
        f"Hiz:   {hiz_buyuklugu:.1f} m/s",
        f"Hedefe mesafe: {mesafe:.1f} m",
        "Sol tik: yeni hedef   |   ESC: cikis",
    ]
    for i, metin in enumerate(satirlar):
        yuzey = font.render(metin, True, cfg.YAZI_RENGI)
        ekran.blit(yuzey, (10, 10 + i * 22))

    pygame.display.flip()   # çizdiklerimizi ekrana bas


def main():
    pygame.init()
    ekran = pygame.display.set_mode((cfg.GENISLIK, cfg.YUKSEKLIK))
    pygame.display.set_caption("UAV Suru - Adim 1: Tek drone")
    saat = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 18)

    # Drone'un durumu. Konumlar NumPy dizisi: (x, y)
    # float kullanıyoruz çünkü drone her adımda küçük, ondalıklı miktarlarda ilerler.
    konum = np.array([cfg.GENISLIK / 2, cfg.YUKSEKLIK / 2], dtype=float)
    hedef = konum.copy()          # başta hedef = kendi konumu, yani duruyor
    hiz = np.zeros(2)

    calisiyor = True
    while calisiyor:
        # 1) OLAYLAR: kullanıcı ne yaptı?
        for olay in pygame.event.get():
            if olay.type == pygame.QUIT:
                calisiyor = False
            elif olay.type == pygame.KEYDOWN and olay.key == pygame.K_ESCAPE:
                calisiyor = False
            elif olay.type == pygame.MOUSEBUTTONDOWN and olay.button == 1:
                hedef = np.array(olay.pos, dtype=float)

        # 2) GÜNCELLE: fizik / karar
        hiz = hizi_hesapla(konum, hedef)
        konum = konum + hiz * cfg.DT        # yeni konum = eski konum + hız × zaman

        # 3) ÇİZ
        ciz(ekran, font, konum, hiz, hedef)

        # 4) BEKLE: döngüyü saniyede FPS kez çalışacak şekilde yavaşlat
        saat.tick(cfg.FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
