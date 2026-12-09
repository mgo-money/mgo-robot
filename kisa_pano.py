"""Shorts (1080x1920) icin koyu keceli pano: gorseller iğneyle asili, buyuk, geldikce duzen degisir.
Kullanim (metinler.json sahnesinde): "pano": [{"dosya": "ozel/x.jpg", "bas": 0.3}, {"dosya": "ozel/y.jpg", "bas": 3.0}]
Gorseller y=340..1370 guvenli bolgede kalir (ust rozet ve alt altyazi alani bos)."""
import math
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

G, Y = 1080, 1920
FPS = 30
KENAR = 14          # beyaz kagit kenari (px, tam boyutta)
PAD = 46            # golge payi
GEC = 0.6           # duzen gecis suresi (sn)


def _tahta():
    rng = np.random.default_rng(11)
    yy, xx = np.mgrid[0:Y, 0:G]
    d = np.sqrt(((xx - G / 2) / (G / 2)) ** 2 + ((yy - Y / 2) / (Y / 2)) ** 2)
    v = 1 - 0.28 * np.clip(d, 0, 1.4)
    taban = np.zeros((Y, G, 3), np.float32)
    taban[...] = (52, 72, 112)
    n = Image.fromarray(np.clip(128 + rng.normal(0, 46, (Y // 3, G // 3)), 0, 255).astype(np.uint8)).resize((G, Y), Image.BILINEAR)
    n = np.asarray(n, np.float32)[..., None] - 128
    ince = rng.normal(0, 4, (Y, G, 1)).astype(np.float32)
    arr = taban * v[..., None] + n * 0.14 + ince
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")


def _kart(yol, kutu_w, kutu_h, pin_renk):
    """Tam boyutlu kart: beyaz kenar + golge + iğne. Donus: (RGBA kart, govde_w, govde_h)."""
    im = Image.open(yol).convert("RGB")
    o = min((kutu_w - 2 * KENAR) / im.width, (kutu_h - 2 * KENAR) / im.height)
    w, h = max(8, int(im.width * o)), max(8, int(im.height * o))
    im = im.resize((w, h), Image.LANCZOS)
    gw, gh = w + 2 * KENAR, h + 2 * KENAR
    kart = Image.new("RGBA", (gw + 2 * PAD, gh + 2 * PAD), (0, 0, 0, 0))
    golge = Image.new("RGBA", kart.size, (0, 0, 0, 0))
    ImageDraw.Draw(golge).rectangle([PAD + 8, PAD + 14, PAD + gw + 8, PAD + gh + 14], fill=(0, 0, 0, 150))
    golge = golge.filter(ImageFilter.GaussianBlur(float(14)))
    kart.alpha_composite(golge)
    govde = Image.new("RGBA", (gw, gh), (244, 241, 232, 255))
    govde.paste(im, (KENAR, KENAR))
    kart.alpha_composite(govde, (PAD, PAD))
    d = ImageDraw.Draw(kart)
    cx, cy, r = kart.width // 2, PAD + 4, 20
    d.ellipse([cx - r + 4, cy - r + 10, cx + r + 4, cy + r + 10], fill=(0, 0, 0, 120))   # iğne golgesi
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=pin_renk)
    d.ellipse([cx - r + 6, cy - r + 5, cx - r + 15, cy - r + 13], fill=(255, 255, 255, 190))
    return kart, gw, gh


def _sigdir(en, boy, hucre_w, hucre_h):
    w = min(hucre_w, hucre_h * en / boy)
    return w, w * boy / en


def _duzen(n, oran):
    """n gorselin kutulari: [(cx, cy, hucre_w, hucre_h, aci)]. Gorsellerin en/boy oranina gore en buyuk gorunen duzen secilir."""
    import itertools
    x0, y0, x1, y1 = 20, 330, 1060, 1380
    W, H, B = x1 - x0, y1 - y0, 28
    adaylar = []
    if n == 1:
        adaylar.append([(x0, y0, x1, y1)])
    elif n == 2:
        for r in [i / 20 for i in range(6, 15)]:
            h1 = int((H - B) * r)
            adaylar.append([(x0, y0, x1, y0 + h1), (x0, y0 + h1 + B, x1, y1)])
            w1 = int((W - B) * r)
            adaylar.append([(x0, y0, x0 + w1, y1), (x0 + w1 + B, y0, x1, y1)])
    else:
        for r in [i / 20 for i in range(6, 15)]:
            for s in [i / 20 for i in range(6, 15)]:
                h1 = int((H - B) * r)
                w1 = int((W - B) * s)
                adaylar.append([(x0, y0, x1, y0 + h1), (x0, y0 + h1 + B, x0 + w1, y1), (x0 + w1 + B, y0 + h1 + B, x1, y1)])
                w2 = int((W - B) * r)
                h2 = int((H - B) * s)
                adaylar.append([(x0, y0, x0 + w2, y1), (x0 + w2 + B, y0, x1, y0 + h2), (x0 + w2 + B, y0 + h2 + B, x1, y1)])
    en_iyi, puan = None, -1
    for hucreler in adaylar:
        for sira in itertools.permutations(range(n)):
            alanlar = []
            for j in range(n):
                a, b, c, d = hucreler[sira[j]]
                w, h = _sigdir(oran[j], 1.0, c - a, d - b)
                alanlar.append(w * h)
            top = min(alanlar) + 0.25 * sum(alanlar)     # hicbiri minik kalmasin
            if top > puan:
                puan, en_iyi = top, (hucreler, sira)
    hucreler, sira = en_iyi
    acilar = [-1.6, 1.4, -1.0]
    sonuc = []
    for j in range(n):
        a, b, c, d = hucreler[sira[j]]
        sonuc.append(((a + c) / 2, (b + d) / 2, c - a, d - b, acilar[j] if n > 1 else -1.0))
    return sonuc


def _ease(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def pano_klip(yol_listesi_bilgi, sure, cikis, ffmpeg="ffmpeg"):
    """yol_listesi_bilgi: [{"dosya": mutlak/yol, "bas": sn}]; sure: sahne suresi (sn). Donus: cikis yolu ya da None."""
    ogeler = sorted(yol_listesi_bilgi, key=lambda o: o["bas"])[:3]
    n = len(ogeler)
    resimler = []
    for o in ogeler:
        with Image.open(o["dosya"]) as im:
            resimler.append(im.size)
    oranlar = [w / h for w, h in resimler]
    duzenler = {k: _duzen(k, oranlar[:k]) for k in range(1, n + 1)}
    # her gorselin tam boyutlu karti: en buyuk hucre (kendi tek basina duzeni) ile uretilir
    pinler = [(210, 40, 45, 255), (232, 178, 56, 255), (210, 40, 45, 255)]
    kartlar = []
    for i, o in enumerate(ogeler):
        kw, kh = 990, 1010
        kartlar.append(_kart(o["dosya"], kw, kh, pinler[i % 3]))
    tahta = _tahta()
    toplam = int(round(sure * FPS))
    komut = [ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{G}x{Y}", "-r", str(FPS),
             "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", cikis]
    p = subprocess.Popen(komut, stdin=subprocess.PIPE)
    gelis = [o["bas"] for o in ogeler]
    try:
        for f in range(toplam):
            t = f / FPS
            gorunen = sum(1 for g in gelis if t >= g)
            kare = tahta.copy()
            if gorunen:
                m = gorunen
                p_ = _ease((t - gelis[m - 1]) / GEC)
                nefes = 1.0 + 0.018 * (t / max(sure, 0.1))
                for j in range(m):
                    hedef = duzenler[m][j]
                    cx, cy, hw, hh, aci = hedef
                    if j < m - 1 and m > 1:
                        onceki = duzenler[m - 1][j]
                        cx, cy, hw, hh, aci = [onceki[q] + (hedef[q] - onceki[q]) * p_ for q in range(5)]
                    alfa, olcek, kay = 1.0, 1.0, 0.0
                    if j == m - 1:
                        alfa, olcek, kay = p_, 1.0 + 0.12 * (1 - p_), -150 * (1 - p_)
                    kart, gw, gh = kartlar[j]
                    w, h = _sigdir(gw, gh, hw, hh)
                    sc = (w / gw) * olcek * nefes
                    if sc <= 0.02:
                        continue
                    k2 = kart.resize((max(2, int(kart.width * sc)), max(2, int(kart.height * sc))), Image.BICUBIC)
                    k2 = k2.rotate(aci, resample=Image.BICUBIC, expand=True)
                    if alfa < 0.999:
                        a = np.asarray(k2.split()[3], np.float32) * float(alfa)
                        k2.putalpha(Image.fromarray(a.astype(np.uint8)))
                    kare.alpha_composite(k2, (int(cx - k2.width / 2), int(cy + kay - k2.height / 2)))
            p.stdin.write(np.asarray(kare.convert("RGB")).tobytes())
        p.stdin.close()
        p.wait()
    except Exception:
        try:
            p.kill()
        except Exception:
            pass
        raise
    return cikis if os.path.exists(cikis) and p.returncode == 0 else None


if __name__ == "__main__":      # yerel deneme: python kisa_pano.py
    import sys
    d = "ozel/"
    ogeler = [{"dosya": d + "ulker_fabrika_eski.jpg", "bas": 0.3}, {"dosya": d + "ulker_sabri_ogullar.jpg", "bas": 2.5},
              {"dosya": d + "ulker_fabrika_yeni.jpg", "bas": 4.5}]
    pano_klip(ogeler, 7.0, "/tmp/pano_test.mp4")
    print("ok")


def tahta_klip(sure, cikis, ffmpeg="ffmpeg"):
    """Gorselsiz pano (cizim sahneleri icin ayni koyu kece zemin)."""
    png = cikis + ".png"
    _tahta().convert("RGB").save(png)
    r = subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS), "-i", png, "-t", f"{sure:.2f}",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", cikis])
    return cikis if r.returncode == 0 and os.path.exists(cikis) else None
