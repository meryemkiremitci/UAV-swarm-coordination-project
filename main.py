# main.py
# ADIM 2: Birden fazla drone.
# Her drone rastgele bir hedefe gider ve orada durur.
# Sol tık: bütün drone'lar tıklanan noktaya gider.
# R: herkese yeni rastgele hedef.

import numpy as np
import pygame

import config as cfg
from drone import Drone


def rastgele_nokta(rng):
    """Pencere içinde, kenarlardan KENAR_BOSLUGU kadar uzakta rastgele bir (x, y) üretir."""
    x = rng.uniform(cfg.KENAR_BOSLUGU, cfg.GENISLIK - cfg.KENAR_BOSLUGU)
    y = rng.uniform(cfg.KENAR_BOSLUGU, cfg.YUKSEKLIK - cfg.KENAR_BOSLUGU)
    return np.array([x, y])


def suru_olustur(rng):
    """N_DRONE tane drone'u rastgele başlangıç konumlarıyla oluşturur ve liste olarak döndürür."""
    dronelar = []
    for i in range(cfg.N_DRONE):
        d = Drone(drone_id=i, konum=rastgele_nokta(rng))
        d.hedef_ata(rastgele_nokta(rng))
        dronelar.append(d)
    return dronelar


def ciz_drone(ekran, font, d):
    """Tek bir drone'u (ve hedefini) çizer."""
    # Drone ile hedefi arasında ince çizgi
    pygame.draw.line(ekran, cfg.CIZGI_RENGI, d.konum, d.hedef, 1)

    # Hedef: drone'un kendi renginde küçük artı işareti
    hx, hy = d.hedef
    pygame.draw.line(ekran, d.renk, (hx - 6, hy), (hx + 6, hy), 2)
    pygame.draw.line(ekran, d.renk, (hx, hy - 6), (hx, hy + 6), 2)

    # Drone gövdesi
    pygame.draw.circle(ekran, d.renk, d.konum, cfg.DRONE_YARICAP)

    # Hız yönü ("burun")
    hiz_buyuklugu = np.linalg.norm(d.hiz)
    if hiz_buyuklugu > 0:
        burun = d.konum + d.hiz / hiz_buyuklugu * (cfg.DRONE_YARICAP + 8)
        pygame.draw.line(ekran, (255, 255, 255), d.konum, burun, 2)

    # Drone numarası (gövdenin sağ üstünde)
    etiket = font.render(str(d.id), True, cfg.YAZI_RENGI)
    ekran.blit(etiket, (d.konum[0] + cfg.DRONE_YARICAP, d.konum[1] - 2 * cfg.DRONE_YARICAP))


def ciz(ekran, font, dronelar):
    ekran.fill(cfg.ARKAPLAN)
    for d in dronelar:
        ciz_drone(ekran, font, d)

    # Kaç drone hedefine vardı? (True'lar 1, False'lar 0 sayılır -> sum ile sayarız)
    varan = sum(d.vardi_mi() for d in dronelar)
    satirlar = [
        f"Drone sayisi: {len(dronelar)}   |   Hedefe varan: {varan}/{len(dronelar)}",
        "Sol tik: hepsi oraya  |  R: yeni rastgele hedefler  |  ESC: cikis",
    ]
    for i, metin in enumerate(satirlar):
        ekran.blit(font.render(metin, True, cfg.YAZI_RENGI), (10, 10 + i * 22))

    pygame.display.flip()


def main():
    pygame.init()
    ekran = pygame.display.set_mode((cfg.GENISLIK, cfg.YUKSEKLIK))
    pygame.display.set_caption("UAV Suru - Adim 2: Cok drone")
    saat = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 18)

    # Rastgele sayı üreteci. Aynı SEED -> her çalıştırmada aynı senaryo.
    rng = np.random.default_rng(cfg.SEED)
    dronelar = suru_olustur(rng)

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
            elif olay.type == pygame.MOUSEBUTTONDOWN and olay.button == 1:
                for d in dronelar:
                    d.hedef_ata(olay.pos)

        # 2) GÜNCELLE: her drone kendi adımını atar
        for d in dronelar:
            d.guncelle(cfg.DT)

        # 3) ÇİZ
        ciz(ekran, font, dronelar)

        # 4) BEKLE
        saat.tick(cfg.FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
