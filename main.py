# main.py
# ADIM 3: Çarpışma önleme (yapay potansiyel alan) + iki aşamalı güncelleme.
#
# Tuşlar:
#   Sol tık : bütün drone'lar tıklanan noktaya gider
#   R       : herkese yeni rastgele hedef
#   T       : TEST - drone'lar bir çemberin üstüne dizilir, hedefleri tam karşı taraf
#   G       : yardımcı çizimleri (algılama menzili, komşu çizgileri) aç/kapat
#   ESC     : çıkış

import numpy as np
import pygame

import config as cfg
from drone import Drone
from metrics import min_ikili_mesafe


# ======================================================================
# SİMÜLATÖR (dünya) tarafı: her şeyi bilen kısım
# ======================================================================
def rastgele_nokta(rng):
    """Pencere içinde, kenarlardan KENAR_BOSLUGU kadar uzakta rastgele bir (x, y) üretir."""
    x = rng.uniform(cfg.KENAR_BOSLUGU, cfg.GENISLIK - cfg.KENAR_BOSLUGU)
    y = rng.uniform(cfg.KENAR_BOSLUGU, cfg.YUKSEKLIK - cfg.KENAR_BOSLUGU)
    return np.array([x, y])


def suru_olustur(rng):
    dronelar = []
    for i in range(cfg.N_DRONE):
        d = Drone(drone_id=i, konum=rastgele_nokta(rng))
        d.hedef_ata(rastgele_nokta(rng))
        dronelar.append(d)
    return dronelar


def algila(dronelar, drone):
    """SİMÜLATÖRÜN görevi: 'drone' sensörüyle kimleri görebiliyor?
    Gerçekte bunu fizik belirler (kamera/radar menzili). Simülatör her şeyi bildiği
    için bu hesabı o yapar ve drone'a SADECE menzil içindekileri verir.

    Dönüş: [(komsu_id, komsu_konum_kopyasi), ...]
    .copy() neden? Drone'a komşunun 'o anki fotoğrafını' veriyoruz. Asıl diziyi
    verseydik, komşu hareket edince drone'un elindeki bilgi de gizlice değişirdi."""
    komsular = []
    for diger in dronelar:
        if diger is drone:
            continue                                  # kendini algılamaz
        if np.linalg.norm(diger.konum - drone.konum) <= cfg.ALGILAMA_MENZILI:
            komsular.append((diger.id, diger.konum.copy()))
    return komsular


def senaryo_cember(dronelar):
    """Test senaryosu: drone'ları ekran ortasındaki bir çemberin üstüne eşit aralıklarla diz,
    her birinin hedefi çemberin TAM KARŞI noktası olsun. Hepsi aynı anda merkezden geçmek
    zorunda kalır -> çarpışma önlemenin en zor sınavlarından biri (literatürde klasik test)."""
    merkez = np.array([cfg.GENISLIK / 2, cfg.YUKSEKLIK / 2])
    yaricap = min(cfg.GENISLIK, cfg.YUKSEKLIK) / 2 - cfg.KENAR_BOSLUGU
    n = len(dronelar)
    for i, d in enumerate(dronelar):
        aci = 2 * np.pi * i / n                       # 360 dereceyi n eşit parçaya böl
        nokta = merkez + yaricap * np.array([np.cos(aci), np.sin(aci)])
        d.konum = nokta
        d.hiz = np.zeros(2)
        d.hedef_ata(merkez - (nokta - merkez))       # merkeze göre simetrik nokta


# ======================================================================
# ÇİZİM
# ======================================================================
def ciz_drone(ekran, font, d):
    if cfg.YARDIMCI_CIZIM:
        # Algılama menzili ve itme menzili halkaları
        pygame.draw.circle(ekran, cfg.YARDIMCI_RENK, d.konum, cfg.ALGILAMA_MENZILI, 1)
        pygame.draw.circle(ekran, cfg.YARDIMCI_RENK, d.konum, cfg.ITME_MENZILI, 1)
        # Algıladığı komşulara çizgi
        for _, komsu_konum in d.son_komsular:
            pygame.draw.line(ekran, cfg.YARDIMCI_RENK, d.konum, komsu_konum, 1)

    pygame.draw.line(ekran, cfg.CIZGI_RENGI, d.konum, d.hedef, 1)

    hx, hy = d.hedef
    pygame.draw.line(ekran, d.renk, (hx - 6, hy), (hx + 6, hy), 2)
    pygame.draw.line(ekran, d.renk, (hx, hy - 6), (hx, hy + 6), 2)

    pygame.draw.circle(ekran, d.renk, d.konum, cfg.DRONE_YARICAP)

    hiz_buyuklugu = np.linalg.norm(d.hiz)
    if hiz_buyuklugu > 0:
        burun = d.konum + d.hiz / hiz_buyuklugu * (cfg.DRONE_YARICAP + 8)
        pygame.draw.line(ekran, (255, 255, 255), d.konum, burun, 2)

    etiket = font.render(str(d.id), True, cfg.YAZI_RENGI)
    ekran.blit(etiket, (d.konum[0] + cfg.DRONE_YARICAP, d.konum[1] - 2 * cfg.DRONE_YARICAP))


def ciz(ekran, font, dronelar, olcum):
    ekran.fill(cfg.ARKAPLAN)
    for d in dronelar:
        ciz_drone(ekran, font, d)

    varan = sum(d.vardi_mi() for d in dronelar)
    ihlal_var = olcum["simdiki_min"] < cfg.GUVENLIK_MESAFESI

    satirlar = [
        (f"Drone sayisi: {len(dronelar)}   |   Hedefe varan: {varan}/{len(dronelar)}", cfg.YAZI_RENGI),
        (f"Min mesafe: {olcum['simdiki_min']:.1f}   (bu senaryoda en dusuk: {olcum['en_dusuk']:.1f}"
         f"  |  guvenlik siniri: {cfg.GUVENLIK_MESAFESI:.0f})",
         cfg.UYARI_RENGI if ihlal_var else cfg.YAZI_RENGI),
        (f"Ihlalli kare sayisi: {olcum['ihlal_kare']}", cfg.YAZI_RENGI),
        ("Sol tik: hepsi oraya | R: rastgele | T: cember testi | G: yardimci cizim | ESC", cfg.YAZI_RENGI),
    ]
    for i, (metin, renk) in enumerate(satirlar):
        ekran.blit(font.render(metin, True, renk), (10, 10 + i * 22))

    pygame.display.flip()


def olcumu_sifirla():
    """Yeni bir senaryo başladığında metrikleri sıfırla ki eski senaryonunkiyle karışmasın."""
    return {"simdiki_min": float("inf"), "en_dusuk": float("inf"), "ihlal_kare": 0}


# ======================================================================
# ANA DÖNGÜ
# ======================================================================
def main():
    pygame.init()
    ekran = pygame.display.set_mode((cfg.GENISLIK, cfg.YUKSEKLIK))
    pygame.display.set_caption("UAV Suru - Adim 3: Carpisma onleme")
    saat = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 18)

    rng = np.random.default_rng(cfg.SEED)
    dronelar = suru_olustur(rng)
    olcum = olcumu_sifirla()

    calisiyor = True
    while calisiyor:
        # 1) OLAYLAR
        for olay in pygame.event.get():
            if olay.type == pygame.QUIT:
                calisiyor = False
            elif olay.type == pygame.KEYDOWN:
                if olay.key == pygame.K_ESCAPE:
                    calisiyor = False
                elif olay.key == pygame.K_r:
                    for d in dronelar:
                        d.hedef_ata(rastgele_nokta(rng))
                    olcum = olcumu_sifirla()
                elif olay.key == pygame.K_t:
                    senaryo_cember(dronelar)
                    olcum = olcumu_sifirla()
                elif olay.key == pygame.K_g:
                    cfg.YARDIMCI_CIZIM = not cfg.YARDIMCI_CIZIM
            elif olay.type == pygame.MOUSEBUTTONDOWN and olay.button == 1:
                for d in dronelar:
                    d.hedef_ata(olay.pos)
                olcum = olcumu_sifirla()

        # 2) GÜNCELLE - iki aşamalı
        # 2a) KARAR: önce herkesin komşu listesini AYNI ANDA (kimse hareket etmeden) çıkar
        komsu_listeleri = [algila(dronelar, d) for d in dronelar]
        for d, komsular in zip(dronelar, komsu_listeleri):
            d.karar_ver(komsular)
        # 2b) HAREKET: herkes seçtiği hızla ilerlesin
        for d in dronelar:
            d.hareket_et(cfg.DT)

        # 3) ÖLÇ
        m = min_ikili_mesafe(dronelar)
        olcum["simdiki_min"] = m
        olcum["en_dusuk"] = min(olcum["en_dusuk"], m)
        if m < cfg.GUVENLIK_MESAFESI:
            olcum["ihlal_kare"] += 1

        # 4) ÇİZ
        ciz(ekran, font, dronelar, olcum)

        # 5) BEKLE
        saat.tick(cfg.FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
