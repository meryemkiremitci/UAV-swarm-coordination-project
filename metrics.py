# metrics.py
# Simülasyonu ÖLÇEN fonksiyonlar. Bunlar drone'ların bir parçası değil;
# dışarıdan bakan bir gözlemcinin (bizim) hesapladığı sayılar.
# Bu yüzden tüm drone'lara erişmeleri sorun değil.

import numpy as np


def min_ikili_mesafe(dronelar):
    """Sürüdeki en yakın iki drone arasındaki mesafeyi döndürür.
    Çarpışma riskinin temel metriği budur."""
    en_kucuk = float("inf")       # "sonsuz" ile başla; ilk gerçek mesafe bundan küçük olur
    n = len(dronelar)
    # Her çifti bir kez kontrol et: (0,1), (0,2), ..., (1,2), ...
    # j'yi i+1'den başlatarak hem (1,0)'ı tekrar saymayı hem de (0,0)'ı önlüyoruz.
    for i in range(n):
        for j in range(i + 1, n):
            d = np.linalg.norm(dronelar[i].konum - dronelar[j].konum)
            if d < en_kucuk:
                en_kucuk = d
    return en_kucuk
