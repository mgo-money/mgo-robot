"""Gorsel aramalarinin eski ve yeni yontemle kac sahnede HAREKETLI VIDEO bulabildigini olcer.
(Sadece Pixabay arama bilgisi; indirme yok.) Sonuc: gorsel_olcum.txt"""
import json
import os
import time

import robot

anahtar = robot.pixabay_anahtari()
metinler = json.load(open("metinler.json", encoding="utf-8"))
sahne_aramalari = []
SADECE = [x for x in os.environ.get("SADECE", "").split(",") if x]
for m in metinler:
    if m.get("yapildi"):
        continue  # sadece siradaki (henuz yapilmamis) metinler
    if SADECE and f"{m['kanal']}_{m['id']}" not in SADECE:
        continue
    for s in m["sahneler"]:
        g = s.get("gorsel") or []
        if isinstance(g, str):
            g = [g]
        if g:
            sahne_aramalari.append((m["kanal"], m["id"], g))


def say(tur, a):
    time.sleep(1.5)  # Pixabay: dakikada 100 istek
    return robot._pixabay_ara(tur, a, anahtar)


def video_var(a):
    time.sleep(1.5)
    return len(robot._video_adaylari(a, anahtar, set()))


eski_video = yeni_video = foto_gerekli = 0
satirlar = []
for kanal, mid, g in sahne_aramalari:
    eski = any(video_var(a) for a in g[:1])           # eski: sahnenin ilk aramasinda video
    yeni_a = next((a for a in robot.arama_katmanlari(g) if video_var(a)), None)
    eski_video += bool(eski)
    yeni_video += bool(yeni_a)
    if not yeni_a:
        foto_gerekli += 1
    satirlar.append(f"{kanal}_{mid} {g} eski={'video' if eski else 'FOTO'} yeni={('video: ' + yeni_a) if yeni_a else 'FOTO'}")
n = len(sahne_aramalari)
ozet = (f"Sahne sayisi: {n}\nEski yontem video bulan: {eski_video}\nYeni yontem video bulan: {yeni_video}\n"
        f"Hala fotografa dusen: {foto_gerekli}\n\n")
open("gorsel_olcum.txt", "w", encoding="utf-8").write(ozet + "\n".join(satirlar) + "\n")
print(ozet)
