# Efekt kutuphanesi (TEST). Canli robota (robot.py) dokunmaz; sadece test videosunda kullanilir.
# Her efekt: ciz_xxx(img, t, ...) -> img (RGBA, 1080x1920) uzerine cizer. t = efektin basindan beri gecen saniye.

import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

G, Y = 1080, 1920
KLASOR = os.path.dirname(os.path.abspath(__file__))

ALTIN = (227, 179, 65)
KOYU = (9, 17, 38)
PANEL = (14, 27, 58)
CERCEVE = (70, 88, 130)
YAZI = (244, 241, 232)
SOLUK = (150, 160, 175)
YESIL = (64, 201, 120)
KIRMIZI = (226, 72, 61)
MAVI = (96, 140, 230)
TURUNCU = (255, 170, 40)

_fontlar = {}


def anton(boyut):
    k = ("a", boyut)
    if k not in _fontlar:
        _fontlar[k] = ImageFont.truetype(os.path.join(KLASOR, "fontlar", "Anton-Regular.ttf"), boyut)
    return _fontlar[k]


def kalin(boyut):
    k = ("k", boyut)
    if k not in _fontlar:
        for yol in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", r"C:\Windows\Fonts\seguibl.ttf"]:
            if os.path.exists(yol):
                _fontlar[k] = ImageFont.truetype(yol, boyut)
                break
        else:
            _fontlar[k] = ImageFont.load_default(boyut)
    return _fontlar[k]


# ---------------------------------------------------------------- yardimcilar

def sinir(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def yumusak(x):
    x = sinir(x)
    return x * x * (3 - 2 * x)


def cikis_ease(x):
    x = sinir(x)
    return 1 - (1 - x) ** 3


def geri(x):
    """Hafif tasip yerine oturan 'pop' hareketi."""
    x = sinir(x)
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def alfa_uygula(katman, a):
    if a >= 0.999:
        return katman
    r, g, b, al = katman.split()
    al = al.point(lambda v: int(v * a))
    katman.putalpha(al)
    return katman


def yapistir(img, katman, merkez, olcek=1.0, alfa=1.0, aci=0.0):
    if alfa <= 0.01 or olcek <= 0.01:
        return
    k = katman
    if aci:
        k = k.rotate(aci, resample=Image.BICUBIC, expand=True)
    if abs(olcek - 1.0) > 0.005:
        k = k.resize((max(1, int(k.size[0] * olcek)), max(1, int(k.size[1] * olcek))), Image.BILINEAR)
    k = alfa_uygula(k.copy(), alfa)
    x = int(merkez[0] - k.size[0] / 2)
    y = int(merkez[1] - k.size[1] / 2)
    img.alpha_composite(k, (x, y)) if (0 <= x and 0 <= y and x + k.size[0] <= img.size[0] and y + k.size[1] <= img.size[1]) \
        else _guvenli(img, k, x, y)


def _guvenli(img, k, x, y):
    tmp = Image.new("RGBA", img.size, (0, 0, 0, 0))
    tmp.paste(k, (x, y))
    img.alpha_composite(tmp)


def yazi(d, xy, metin, f, renk=YAZI, anchor="mm", kontur=0, kontur_renk=(3, 7, 18)):
    d.text(xy, metin, font=f, fill=renk, anchor=anchor, stroke_width=kontur, stroke_fill=kontur_renk)


def golge_kutu(katman, kutu, radius, dolgu, cerceve=None, genislik=3, golge=True):
    if golge:
        g = Image.new("RGBA", katman.size, (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        x0, y0, x1, y1 = kutu
        gd.rounded_rectangle([x0, y0 + 14, x1, y1 + 14], radius=radius, fill=(0, 0, 0, 140))
        g = g.filter(ImageFilter.GaussianBlur(14))
        katman.alpha_composite(g)
    d = ImageDraw.Draw(katman)
    d.rounded_rectangle(kutu, radius=radius, fill=dolgu, outline=cerceve, width=genislik)


# ---------------------------------------------------------------- 1) abone ol animasyonu

def _zil(boyut=120, renk=YAZI):
    k = Image.new("RGBA", (boyut, boyut), (0, 0, 0, 0))
    d = ImageDraw.Draw(k)
    s = boyut / 120
    d.ellipse([30 * s, 18 * s, 90 * s, 78 * s], fill=renk)
    d.polygon([(30 * s, 52 * s), (90 * s, 52 * s), (102 * s, 88 * s), (18 * s, 88 * s)], fill=renk)
    d.rounded_rectangle([14 * s, 84 * s, 106 * s, 94 * s], radius=5 * s, fill=renk)
    d.ellipse([50 * s, 92 * s, 70 * s, 112 * s], fill=renk)
    d.ellipse([54 * s, 8 * s, 66 * s, 20 * s], fill=renk)
    return k


def _logo(boyut=110):
    k = Image.new("RGBA", (boyut, boyut), (0, 0, 0, 0))
    d = ImageDraw.Draw(k)
    s = boyut / 110
    d.rounded_rectangle([0, 0, boyut - 1, boyut - 1], radius=int(26 * s), fill=ALTIN)
    d.line([(18 * s, 78 * s), (40 * s, 56 * s), (57 * s, 66 * s), (86 * s, 30 * s)], fill=KOYU, width=int(10 * s), joint="curve")
    d.line([(66 * s, 28 * s), (88 * s, 28 * s), (88 * s, 50 * s)], fill=KOYU, width=int(10 * s), joint="curve")
    return k


def _parmak(boyut=200):
    """Dokunan el: isaret parmagi yukari-sola egik, basparmak yanda, kalan parmaklar kapali."""
    k = 4
    W = boyut * k
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u = W / 200
    kon, dol = (30, 30, 40, 255), (255, 255, 255, 255)
    d.rounded_rectangle([46 * u, 96 * u, 150 * u, 196 * u], radius=36 * u, fill=dol, outline=kon, width=int(5 * u))
    for x in (66, 92, 118):                            # kapali parmaklar (alt kenarda bogumlar)
        d.rounded_rectangle([x * u, 120 * u, (x + 26) * u, 168 * u], radius=13 * u, fill=dol, outline=kon, width=int(4 * u))
    d.rounded_rectangle([50 * u, 112 * u, 92 * u, 152 * u], radius=20 * u, fill=dol, outline=kon, width=int(4 * u))  # basparmak
    d.rounded_rectangle([60 * u, 6 * u, 98 * u, 130 * u], radius=19 * u, fill=dol, outline=kon, width=int(5 * u))   # isaret
    im = im.rotate(24, resample=Image.BICUBIC, center=(80 * u, 40 * u))
    return im.resize((boyut, boyut), Image.LANCZOS)


def ciz_abone(img, t, sure=3.4, kanal="MGO FİNANS", tik_an=1.25, merkez_y=1270):
    """Alttan pop ile gelen abone kutusu: kirmizi ABONE OL -> parmak basar -> ABONE OLUNDU + zil sallanir."""
    if t < 0 or t > sure:
        return
    gir = geri(t / 0.45)
    cik = yumusak((t - (sure - 0.4)) / 0.4)
    w, h = 900, 200
    ek = 150                                             # parmak icin alt/ust bos alan
    kat = Image.new("RGBA", (w + 60, h + 60 + 2 * ek), (0, 0, 0, 0))
    kart = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    golge_kutu(kart, [30, 20, 30 + w, 20 + h], 44, (18, 24, 44, 245), (90, 105, 150, 255), 3)
    d = ImageDraw.Draw(kart)
    kart.alpha_composite(_logo(124), (60, 58))
    yazi(d, (215, 86), kanal, anton(52), YAZI, "lm")
    yazi(d, (215, 142), "Finans · Ekonomi", kalin(28), SOLUK, "lm")
    basti = t >= tik_an
    bx0, by0, bx1, by1 = 575, 70, 30 + w - 40, 170
    bm = ((bx0 + bx1) / 2, (by0 + by1) / 2)
    if not basti:
        d.rounded_rectangle([bx0, by0, bx1, by1], radius=50, fill=(204, 0, 0, 255))
        yazi(d, bm, "ABONE OL", anton(44), (255, 255, 255), "mm")
    else:
        d.rounded_rectangle([bx0, by0, bx1, by1], radius=50, fill=(60, 66, 90, 255))
        yazi(d, (bm[0] + 42, bm[1]), "ABONE OLUNDU", kalin(26), YAZI, "mm")
        sal = math.sin((t - tik_an) * 26) * 22 * math.exp(-(t - tik_an) * 1.6)
        z = _zil(52, YAZI).rotate(sal, resample=Image.BICUBIC, expand=True)
        kart.alpha_composite(z, (bx0 + 18, (by0 + by1) // 2 - z.size[1] // 2))
    # dokunus halkasi
    if tik_an - 0.25 <= t <= tik_an + 0.35:
        p = sinir((t - (tik_an - 0.25)) / 0.6)
        r = 20 + 70 * p
        halka = Image.new("RGBA", kart.size, (0, 0, 0, 0))
        hd = ImageDraw.Draw(halka)
        hd.ellipse([bm[0] - r, bm[1] - r, bm[0] + r, bm[1] + r], outline=(255, 255, 255, int(220 * (1 - p))), width=6)
        kart.alpha_composite(halka)
    kat.alpha_composite(kart, (0, ek))
    # parmak: sagdan-alttan gelir, butona basar (tik_an), geri cekilir
    t0 = tik_an - 0.75
    if t0 <= t <= tik_an + 0.75:
        if t < tik_an - 0.15:
            p = yumusak((t - t0) / 0.6)                    # yaklasma
            off = (1 - p)
        elif t < tik_an + 0.15:
            off = -0.12 * math.sin(math.pi * (t - (tik_an - 0.15)) / 0.3)   # basma (hafif ileri)
        else:
            off = yumusak((t - (tik_an + 0.15)) / 0.6)     # cekilme
        f = _parmak(200)
        x = int(bm[0] - 60 + 90 * off)
        y = int(ek + bm[1] - 6 + 150 * off)
        kat.alpha_composite(f, (x, y))
    olcek = (0.6 + 0.4 * gir) * (1 - 0.1 * cik)
    yapistir(img, kat, (G // 2, merkez_y), olcek=olcek, alfa=sinir(gir) * (1 - cik))


# ---------------------------------------------------------------- 2) sayac

def ciz_sayac(img, t, bas, bit, on="", son="", ondalik=0, baslik="", etiket="", sure_sayma=1.5, merkez_y=820, renk=ALTIN, boyut=300):
    d = ImageDraw.Draw(img)
    gir = geri(t / 0.35)
    ilerleme = yumusak((t - 0.15) / sure_sayma)
    deger = bas + (bit - bas) * ilerleme
    s = f"{deger:,.{ondalik}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    metin = f"{on}{s}{son}"
    kat = Image.new("RGBA", (G, 520), (0, 0, 0, 0))
    kd = ImageDraw.Draw(kat)
    b = boyut
    while kd.textlength(metin, font=anton(b)) > G - 120 and b > 100:
        b -= 10
    # parlama
    if ilerleme > 0.98:
        pls = 1 + 0.06 * math.sin((t - 0.15 - sure_sayma) * 14) * math.exp(-(t - 0.15 - sure_sayma) * 5)
    else:
        pls = 1
    parla = Image.new("RGBA", kat.size, (0, 0, 0, 0))
    ImageDraw.Draw(parla).text((G // 2, 260), metin, font=anton(b), fill=renk + (170,), anchor="mm")
    parla = parla.filter(ImageFilter.GaussianBlur(22))
    kat.alpha_composite(parla)
    yazi(kd, (G // 2, 260), metin, anton(b), renk, "mm", 10)
    yapistir(img, kat, (G // 2, merkez_y), olcek=(0.85 + 0.15 * gir) * pls, alfa=sinir(gir))
    if baslik:
        satirlar = baslik.split("|")
        for i, sat in enumerate(satirlar):
            yazi(d, (G // 2, 430 + i * 92), sat, anton(78), YAZI, "mm", 7)
    if etiket:
        yazi(d, (G // 2, merkez_y + 250), etiket, kalin(48), YAZI, "mm", 5)


# ---------------------------------------------------------------- 3) kaynak / iddia karti

def ciz_kaynak(img, t, yayin, tarih, satir1, deger, rozet="KESİN", merkez=(G // 2, 900), sure=None, ek=""):
    """Veri/haber karti: buyuk deger, kucuk rozet, EN ALTTA minnacik kaynak yazisi."""
    gir = geri(t / 0.4)
    cik = 0.0 if sure is None else yumusak((t - (sure - 0.35)) / 0.35)
    w, h = 900, 400
    kat = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    kesin = rozet == "KESİN"
    ana = YESIL if kesin else TURUNCU
    golge_kutu(kat, [30, 20, 30 + w, 20 + h], 36, PANEL + (250,), ana + (255,), 4)
    d = ImageDraw.Draw(kat)
    yazi(d, (80, 128), satir1, kalin(36), YAZI, "lm")
    yazi(d, (80, 225), deger, anton(104), ana, "lm", 4)
    metin = ("✔ " if kesin else "⚠ ") + rozet
    rw = d.textlength(metin, font=kalin(28)) + 40
    d.rounded_rectangle([30 + w - 36 - rw, 20 + 26, 30 + w - 36, 20 + 26 + 46], radius=23, fill=ana + (255,))
    yazi(d, (30 + w - 36 - rw / 2, 20 + 49), metin, kalin(28), (10, 12, 22), "mm")
    if ek:
        yazi(d, (80, 310), ek, kalin(30), SOLUK, "lm")
    yazi(d, (80, 20 + h - 30), f"Kaynak: {yayin}" + (f" · {tarih}" if tarih else ""), kalin(20), (140, 150, 175), "lm")
    yapistir(img, kat, merkez, olcek=0.7 + 0.3 * gir - 0.08 * cik, alfa=sinir(gir) * (1 - cik))


# ---------------------------------------------------------------- 4) VS ekrani (iki cubuk)

def ciz_vs(img, t, sol, sag, sol_ad, sag_ad, sol_deger, sag_deger, ust=470, sure=None):
    """sol/sag: 0-1 arasi cubuk uzunlugu."""
    gir = geri(t / 0.4)
    cik = 0.0 if sure is None else yumusak((t - (sure - 0.35)) / 0.35)
    kat = Image.new("RGBA", (G, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(kat)
    ilerle = yumusak((t - 0.25) / 1.1)
    w_max = G - 220
    for i, (ad, oran, dg, renk) in enumerate([(sol_ad, sol, sol_deger, ALTIN), (sag_ad, sag, sag_deger, MAVI)]):
        y0 = 40 + i * 330
        yazi(d, (110, y0 + 30), ad, anton(60), YAZI, "lm", 5)
        yazi(d, (G - 110, y0 + 30), dg, anton(60), renk, "rm", 5)
        d.rounded_rectangle([110, y0 + 90, 110 + w_max, y0 + 190], radius=30, fill=(20, 32, 66, 255))
        bw = max(40, int(w_max * oran * ilerle))
        d.rounded_rectangle([110, y0 + 90, 110 + bw, y0 + 190], radius=30, fill=renk + (255,))
    # VS rozeti
    d.ellipse([G // 2 - 58, 300 - 58, G // 2 + 58, 300 + 58], fill=KIRMIZI + (255,), outline=YAZI + (255,), width=6)
    yazi(d, (G // 2, 304), "VS", anton(60), YAZI, "mm")
    yapistir(img, kat, (G // 2, ust + 380), olcek=0.9 + 0.1 * gir, alfa=sinir(gir) * (1 - cik))


# ---------------------------------------------------------------- 5) ornek balonu

def ciz_balon(img, t, metin_satirlari, baslik="ŞÖYLE DÜŞÜNÜN", sure=None, merkez=(G // 2, 870)):
    gir = geri(t / 0.4)
    cik = 0.0 if sure is None else yumusak((t - (sure - 0.35)) / 0.35)
    w, h = 900, 150 + 100 * len(metin_satirlari) + 40
    kat = Image.new("RGBA", (w + 60, h + 140), (0, 0, 0, 0))
    golge_kutu(kat, [30, 20, 30 + w, 20 + h], 60, (250, 247, 238, 255), ALTIN + (255,), 8)
    d = ImageDraw.Draw(kat)
    # kuyruk
    d.polygon([(200, 20 + h - 6), (300, 20 + h - 6), (190, 20 + h + 100)], fill=(250, 247, 238, 255))
    d.line([(200, 20 + h - 2), (190, 20 + h + 100), (300, 20 + h - 2)], fill=ALTIN + (255,), width=8)
    d.polygon([(206, 20 + h - 10), (294, 20 + h - 10), (196, 20 + h + 88)], fill=(250, 247, 238, 255))
    d.rounded_rectangle([70, 52, 70 + 420, 52 + 62], radius=20, fill=KOYU + (255,))
    yazi(d, (280, 83), baslik, anton(44), ALTIN, "mm")
    # yazi yazilir gibi gelir
    toplam = sum(len(s) for s in metin_satirlari)
    goster = int(toplam * sinir((t - 0.35) / 1.2))
    sayac = 0
    for i, s in enumerate(metin_satirlari):
        kesit = s[:max(0, min(len(s), goster - sayac))]
        sayac += len(s)
        yazi(d, (80, 190 + i * 100), kesit, anton(74), (20, 28, 52), "lm")
    yapistir(img, kat, merkez, olcek=0.6 + 0.4 * gir, alfa=sinir(gir) * (1 - cik))


# ---------------------------------------------------------------- 6) ok ve cember

def ciz_cember(img, t, merkez, yaricap=(320, 90), renk=KIRMIZI, sure_ciz=0.5):
    p = sinir(t / sure_ciz)
    kat = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(kat)
    cx, cy = merkez
    rx, ry = yaricap
    d.arc([cx - rx, cy - ry, cx + rx, cy + ry], start=-100, end=-100 + 380 * p, fill=renk + (255,), width=10)
    img.alpha_composite(kat)


def ciz_ok(img, t, bas, bit, renk=KIRMIZI, kalinlik=26, sure_ciz=0.45):
    p = yumusak(t / sure_ciz)
    x0, y0 = bas
    x1 = x0 + (bit[0] - x0) * p
    y1 = y0 + (bit[1] - y0) * p
    kat = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(kat)
    d.line([(x0, y0), (x1, y1)], fill=renk + (255,), width=kalinlik)
    if p > 0.2:
        ang = math.atan2(y1 - y0, x1 - x0)
        for da in (math.radians(155), math.radians(-155)):
            ax = x1 + math.cos(ang + da) * 70
            ay = y1 + math.sin(ang + da) * 70
            d.line([(x1, y1), (ax, ay)], fill=renk + (255,), width=kalinlik)
    img.alpha_composite(kat)


def ciz_ok_rakam(img, t, yukari, yazi_metin, merkez, renk=None):
    """Kirmizi/yesil ok + rakam: artis yesil yukari, dusus kirmizi asagi."""
    renk = renk or (YESIL if yukari else KIRMIZI)
    gir = geri(t / 0.4)
    kat = Image.new("RGBA", (240 if not yazi_metin else 700, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(kat)
    if yukari:
        d.polygon([(110, 40), (210, 170), (150, 170), (150, 260), (70, 260), (70, 170), (10, 170)], fill=renk + (255,))
    else:
        d.polygon([(110, 260), (210, 130), (150, 130), (150, 40), (70, 40), (70, 130), (10, 130)], fill=renk + (255,))
    if yazi_metin:
        yazi(d, (260, 150), yazi_metin, anton(120), renk, "lm", 6)
    yapistir(img, kat, merkez, olcek=0.7 + 0.3 * gir, alfa=sinir(gir))


# ---------------------------------------------------------------- 7) takvim

def ciz_takvim(img, t, yillar, aralik=0.55, ay="EYLÜL", merkez_y=860, simge=True):
    kat = Image.new("RGBA", (G, 640), (0, 0, 0, 0))
    d = ImageDraw.Draw(kat)
    n = len(yillar)
    genislik = 220
    bosluk = (G - 80 - n * genislik) / (n - 1) if n > 1 else 0
    for i, yil in enumerate(yillar):
        a = geri((t - 0.1 - i * aralik) / 0.35)
        if a <= 0:
            continue
        x0 = 40 + i * (genislik + bosluk)
        y0 = 120 + int((1 - sinir(a)) * 80)
        d.rounded_rectangle([x0, y0, x0 + genislik, y0 + 300], radius=26, fill=(250, 247, 238, 255), outline=ALTIN + (255,), width=6)
        d.rounded_rectangle([x0, y0, x0 + genislik, y0 + 86], radius=26, fill=KIRMIZI + (255,))
        d.rectangle([x0, y0 + 50, x0 + genislik, y0 + 86], fill=KIRMIZI + (255,))
        yazi(d, (x0 + genislik / 2, y0 + 44), ay, anton(46), YAZI, "mm")
        yazi(d, (x0 + genislik / 2, y0 + 170), str(yil), anton(84), (20, 28, 52), "mm")
        # telefon simgesi
        if simge:
            d.rounded_rectangle([x0 + genislik / 2 - 20, y0 + 220, x0 + genislik / 2 + 20, y0 + 280], radius=8, outline=(20, 28, 52, 255), width=5)
    yapistir(img, kat, (G // 2, merkez_y))


# ---------------------------------------------------------------- 8) kisi karti

def ciz_kisi_karti(img, t, ad, rol, buyuk, sure=None, merkez=(G // 2, 860)):
    gir = geri(t / 0.45)
    cik = 0.0 if sure is None else yumusak((t - (sure - 0.4)) / 0.4)
    w, h = 940, 600
    kat = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    golge_kutu(kat, [40, 30, 40 + w, 30 + h], 40, (12, 20, 44, 250), ALTIN + (255,), 6)
    d = ImageDraw.Draw(kat)
    # altin parlama seritleri
    for i in range(6):
        x = 40 + ((t * 120 + i * 190) % (w + 200)) - 100
        d.polygon([(x, 36), (x + 50, 36), (x - 60, 24 + h), (x - 110, 24 + h)], fill=(255, 220, 120, 14))
    yazi(d, (w // 2 + 40, 140), ad, anton(124), YAZI, "mm", 5)
    d.line([(160, 235), (w - 80, 235)], fill=ALTIN + (255,), width=5)
    yazi(d, (w // 2 + 40, 300), rol, kalin(46), SOLUK, "mm")
    parlak = 0.55 + 0.45 * abs(math.sin(t * 3))
    yazi(d, (w // 2 + 40, 470), buyuk, anton(190), tuple(int(c * parlak + 255 * (1 - parlak) * 0.2) for c in ALTIN), "mm", 6)
    yapistir(img, kat, merkez, olcek=0.65 + 0.35 * gir - 0.06 * cik, alfa=sinir(gir) * (1 - cik))


# ---------------------------------------------------------------- 9) konfeti

def ciz_konfeti(img, t, sure=2.4, tohum=7, adet=60):
    if t < 0 or t > sure:
        return
    rng = random.Random(tohum)
    kat = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(kat)
    renkler = [ALTIN, (255, 220, 120), YESIL, MAVI, KIRMIZI, (255, 255, 255)]
    for _ in range(adet):
        x0 = rng.uniform(0, G)
        vx = rng.uniform(-120, 120)
        hiz = rng.uniform(500, 900)
        gecik = rng.uniform(0, 0.5)
        tt = t - gecik
        if tt < 0:
            continue
        x = x0 + vx * tt + 40 * math.sin(tt * 6 + x0)
        y = -60 + hiz * tt
        r = rng.choice(renkler)
        bw, bh = rng.uniform(10, 22), rng.uniform(18, 34)
        a = int(255 * (1 - sinir((t - (sure - 0.5)) / 0.5)))
        d.rounded_rectangle([x, y, x + bw, y + bh], radius=3, fill=r + (a,))
    img.alpha_composite(kat)


# ---------------------------------------------------------------- 10) kucuk ogeler

def ciz_ilerleme(img, oran, y=296):
    d = ImageDraw.Draw(img)
    d.rectangle([0, y, G, y + 8], fill=(255, 255, 255, 40))
    d.rectangle([0, y, int(G * sinir(oran)), y + 8], fill=ALTIN + (255,))


def ciz_etiket(img, metin, xy, renk=SOLUK, alfa=1.0):
    kat = Image.new("RGBA", (960, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(kat)
    w = d.textlength(metin, font=kalin(28)) + 44
    d.rounded_rectangle([0, 0, w, 56], radius=28, fill=(10, 16, 34, 215), outline=CERCEVE + (255,), width=2)
    yazi(d, (22, 28), metin, kalin(28), YAZI, "lm")
    yapistir(img, kat, (xy[0] + 480, xy[1]), alfa=alfa)


def ciz_teaser(img, t, sure=3.0, metin="SONUNU KAÇIRMA! SÜRPRİZ VAR", y=392):
    if t < 0 or t > sure:
        return
    gir = yumusak(t / 0.3)
    cik = yumusak((t - (sure - 0.3)) / 0.3)
    kat = Image.new("RGBA", (900, 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(kat)
    d.rounded_rectangle([0, 0, 899, 89], radius=45, fill=KIRMIZI + (235,))
    yazi(d, (450, 45), metin, anton(44), YAZI, "mm")
    yapistir(img, kat, (G // 2, y), alfa=gir * (1 - cik), olcek=0.9 + 0.1 * gir)


def ciz_soru(img, t, soru_satirlari, secenekler, merkez_y=880):
    gir = geri(t / 0.45)
    kat = Image.new("RGBA", (G, 700), (0, 0, 0, 0))
    d = ImageDraw.Draw(kat)
    for i, s in enumerate(soru_satirlari):
        yazi(d, (G // 2, 60 + i * 100), s, anton(80), YAZI, "mm", 6)
    for i, (harf, metin, renk) in enumerate(secenekler):
        a = geri((t - 0.5 - i * 0.25) / 0.35)
        if a <= 0:
            continue
        y0 = 280 + i * 190 + int((1 - sinir(a)) * 40)
        d.rounded_rectangle([110, y0, G - 110, y0 + 150], radius=40, fill=renk + (int(255 * sinir(a)),))
        yazi(d, (190, y0 + 75), harf, anton(90), (10, 14, 28), "mm")
        yazi(d, (260, y0 + 75), metin, anton(62), (10, 14, 28), "lm")
    yapistir(img, kat, (G // 2, merkez_y), olcek=0.85 + 0.15 * gir, alfa=sinir(gir))


def foto_karti(foto_yolu, genislik=860, yukseklik=620, yuvarlak=36):
    f = Image.open(foto_yolu).convert("RGB")
    oran = max(genislik / f.size[0], yukseklik / f.size[1])
    f = f.resize((int(f.size[0] * oran) + 1, int(f.size[1] * oran) + 1), Image.LANCZOS)
    x = (f.size[0] - genislik) // 2
    y = (f.size[1] - yukseklik) // 2
    f = f.crop((x, y, x + genislik, y + yukseklik)).convert("RGBA")
    maske = Image.new("L", f.size, 0)
    ImageDraw.Draw(maske).rounded_rectangle([0, 0, genislik - 1, yukseklik - 1], radius=yuvarlak, fill=255)
    f.putalpha(maske)
    kat = Image.new("RGBA", (genislik + 60, yukseklik + 60), (0, 0, 0, 0))
    golge_kutu(kat, [30, 20, 30 + genislik, 20 + yukseklik], yuvarlak, (0, 0, 0, 0), ALTIN + (255,), 5)
    kat.alpha_composite(f, (30, 20))
    ImageDraw.Draw(kat).rounded_rectangle([30, 20, 30 + genislik, 20 + yukseklik], radius=yuvarlak, outline=ALTIN + (255,), width=5)
    return kat


def ciz_foto(img, t, kat, sure=None, merkez=(G // 2, 860), yon=1):
    gir = cikis_ease(t / 0.5)
    cik = 0.0 if sure is None else yumusak((t - (sure - 0.35)) / 0.35)
    # yavas zoom
    zoom = 1.0 + 0.04 * sinir(t / 3.0)
    yapistir(img, kat, (merkez[0] + int(yon * 140 * (1 - gir)), merkez[1]), olcek=zoom * (0.9 + 0.1 * gir), alfa=sinir(gir) * (1 - cik))


# ---------------------------------------------------------------- ses efektleri (kodla uretilir, telifsiz)

SR = 44100


def _norm(x, peak=0.9):
    m = np.max(np.abs(x)) or 1.0
    return x / m * peak


def sfx_pop():
    t = np.linspace(0, 0.14, int(SR * 0.14), endpoint=False)
    f = 900 * np.exp(-t * 18) + 220
    ph = 2 * np.pi * np.cumsum(f) / SR
    return _norm(np.sin(ph) * np.exp(-t * 28), 0.7)


def sfx_whoosh(sure=0.5):
    n = int(SR * sure)
    rng = np.random.default_rng(3)
    ruh = rng.standard_normal(n)
    t = np.linspace(0, 1, n)
    # hareketli alcak-gecir: basta kisik, ortada acik, sonda kisik
    out = np.zeros(n)
    prev = 0.0
    for i in range(n):
        a = 0.02 + 0.55 * math.sin(math.pi * t[i]) ** 1.5
        prev = prev + a * (ruh[i] - prev)
        out[i] = prev
    zarf = np.sin(math.pi * t) ** 1.6
    return _norm(out * zarf, 0.6)


def sfx_tik(yuksek=True):
    n = int(SR * 0.05)
    t = np.arange(n) / SR
    f = 2600 if yuksek else 1700
    rng = np.random.default_rng(5)
    return _norm((np.sin(2 * np.pi * f * t) * 0.6 + rng.standard_normal(n) * 0.4) * np.exp(-t * 120), 0.55)


def sfx_zil():
    sure = 1.0
    t = np.arange(int(SR * sure)) / SR
    x = np.sin(2 * np.pi * 1318 * t) * np.exp(-t * 4.5) + 0.6 * np.sin(2 * np.pi * 1760 * t) * np.exp(-t * 5.5)
    x[int(SR * 0.14):] += 0.0
    t2 = t[:len(t) - int(SR * 0.14)]
    x2 = np.sin(2 * np.pi * 1760 * t2) * np.exp(-t2 * 4.5)
    x[int(SR * 0.14):] += 0.8 * x2
    return _norm(x, 0.55)


def sfx_vurus():
    t = np.arange(int(SR * 0.35)) / SR
    f = 120 * np.exp(-t * 9) + 38
    ph = 2 * np.pi * np.cumsum(f) / SR
    rng = np.random.default_rng(9)
    return _norm(np.sin(ph) * np.exp(-t * 9) + 0.25 * rng.standard_normal(len(t)) * np.exp(-t * 40), 0.95)


def sfx_ding():
    t = np.arange(int(SR * 0.9)) / SR
    return _norm(np.sin(2 * np.pi * 1568 * t) * np.exp(-t * 5.5) + 0.4 * np.sin(2 * np.pi * 2349 * t) * np.exp(-t * 7), 0.6)


def sfx_tiktak(tik=True):
    n = int(SR * 0.09)
    t = np.arange(n) / SR
    f = 1500 if tik else 1050
    return _norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 70), 0.5)


def sfx_konfeti():
    n = int(SR * 0.6)
    rng = np.random.default_rng(11)
    t = np.arange(n) / SR
    return _norm(rng.standard_normal(n) * np.exp(-t * 7) * (1 - np.exp(-t * 200)), 0.55)


def sfx_klavye(i=1):
    n = int(SR * 0.075)
    t = np.arange(n) / SR
    rng = np.random.default_rng(20 + i)
    ruh = rng.standard_normal(n)
    f = {1: 1900, 2: 2300, 3: 1600}[i]
    x = (np.sin(2 * np.pi * f * t) * 0.35 + ruh * 0.65) * np.exp(-t * 95)
    alt = np.sin(2 * np.pi * 140 * t) * np.exp(-t * 60) * 0.7
    return _norm(x + alt, 0.5)


def sfx_klavye_enter():
    n = int(SR * 0.14)
    t = np.arange(n) / SR
    rng = np.random.default_rng(31)
    x = (rng.standard_normal(n) * 0.6 + np.sin(2 * np.pi * 1300 * t) * 0.4) * np.exp(-t * 55)
    x += np.sin(2 * np.pi * 110 * t) * np.exp(-t * 35) * 0.9
    return _norm(x, 0.65)


def sfx_fare():
    n = int(SR * 0.22)
    t = np.arange(n) / SR
    rng = np.random.default_rng(41)
    k1 = (rng.standard_normal(n) * 0.5 + np.sin(2 * np.pi * 3000 * t) * 0.5) * np.exp(-t * 260)
    t2 = np.clip(t - 0.09, 0, None)
    k2 = (rng.standard_normal(n) * 0.5 + np.sin(2 * np.pi * 2400 * t) * 0.5) * np.exp(-t2 * 300) * (t >= 0.09) * 0.7
    return _norm(k1 + k2, 0.6)


SFX = {"klavye1": lambda: sfx_klavye(1), "klavye2": lambda: sfx_klavye(2), "klavye3": lambda: sfx_klavye(3),
       "klavye_enter": sfx_klavye_enter, "fare": sfx_fare, "pop": sfx_pop, "whoosh": sfx_whoosh, "tik": lambda: sfx_tik(True), "tok": lambda: sfx_tik(False),
       "zil": sfx_zil, "vurus": sfx_vurus, "ding": sfx_ding, "tiktak": lambda: sfx_tiktak(True),
       "taktuk": lambda: sfx_tiktak(False), "konfeti": sfx_konfeti}


def sfx_parcasi(ad, _onbellek={}):
    if ad not in _onbellek:
        _onbellek[ad] = SFX[ad]()
    return _onbellek[ad]


def sfx_izi(olaylar, toplam_sure, seviye=0.8):
    """olaylar: [(saniye, ad, ses_seviyesi)] -> stereo float32 (n,2)"""
    n = int(SR * toplam_sure)
    iz = np.zeros(n, dtype=np.float32)
    for an, ad, v in olaylar:
        p = sfx_parcasi(ad)
        b = int(an * SR)
        if b >= n or b < 0:
            continue
        e = min(n, b + len(p))
        iz[b:e] += (p[:e - b] * v * seviye).astype(np.float32)
    iz = np.clip(iz, -1, 1)
    return np.stack([iz, iz], axis=1)
