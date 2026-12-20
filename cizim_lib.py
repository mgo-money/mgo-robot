"""Cizim kutuphanesi: ortak, her konuya uyan sade vektor nesneler + hareketler + sahne birlestirici.

Bir videonun sahnesine su yazilir (metinler.json):
  "cizim": {"ogeler": [ {"n": "banka", "x": 540, "y": 500, "b": 1.2, "bas": 0.1, "giris": "pop", "dongu": "pulse"}, ... ]}
  veya hazir sablon: {"sablon": "akis", "adimlar": [{"n": "para"}, {"n": "banka"}, {"n": "kisi"}]}
Koordinatlar: sahne alani 1080 x 1050 (karede y = 330'dan baslar, altyazi alani disarida kalir).
Nesne alanlari: n = nesne adi (NESNELER listesi), x,y konum, b buyukluk (1 = ~300 px), bas = sahne basindan beri sn,
giris: pop|fade|sol|sag|yukari|asagi|dus, dongu: bob|pulse|sarsinti|salinim|don, son = kaybolma zamani,
renk, metin, duygu (kisi icin), ters (ayna).
"""
import json
import math
import random

from PIL import ImageFilter
from PIL import Image, ImageDraw

import efektler as E

G, Y = 1080, 1920
S = 2                     # ic cozunurluk
SW, SH = 1080, 1050       # sahne alani (mantiksal)
ST = 330                  # sahne alaninin karedeki ust konumu
R = 210                   # nesne yari-boyutu (mantiksal)
BOY = 1.3                 # genel buyutme (nesneler ekranda okunakli olsun)

ZEMIN = (11, 22, 18)
IZGARA = (19, 33, 27)
ALTIN = E.ALTIN
KALTIN = (196, 150, 46)
YESIL = (64, 201, 120)
KYESIL = (40, 150, 88)
KIRMIZI = (226, 72, 61)
MAVI = (96, 140, 230)
TURUNCU = (255, 170, 40)
BEYAZ = (244, 241, 232)
KREM = (232, 226, 210)
GRI = (150, 160, 175)
KGRI = (84, 94, 104)
KOYU = (30, 46, 40)
PEMBE = (236, 150, 160)
MOR = (150, 110, 220)
sinir, yumusak, cikis, geri = E.sinir, E.yumusak, E.cikis_ease, E.geri
GOMLEK = [KIRMIZI, MAVI, YESIL, TURUNCU, MOR, BEYAZ, (70, 190, 200)]
TENLER = [(246, 205, 170), (224, 172, 130), (176, 120, 84), (120, 80, 56)]


def _r(c, a=255):
    c = tuple(c)
    return c if len(c) == 4 else c + (a,)


class Cz:
    """Yerel cizici: (0,0) nesnenin merkezi, +-R mantiksal birim."""

    def __init__(c):
        c.im = Image.new("RGBA", (2 * R * S, 2 * R * S), (0, 0, 0, 0))
        c.d = ImageDraw.Draw(c.im)

    def p(c, x, y):
        return ((x + R) * S, (y + R) * S)

    def elips(c, x, y, rx, ry, f):
        a = c.p(x, y)
        c.d.ellipse([a[0] - rx * S, a[1] - ry * S, a[0] + rx * S, a[1] + ry * S], fill=_r(f))

    def halka(c, x, y, r, w, f):
        a = c.p(x, y)
        c.d.ellipse([a[0] - r * S, a[1] - r * S, a[0] + r * S, a[1] + r * S], outline=_r(f), width=max(1, int(w * S)))

    def rect(c, x0, y0, x1, y1, f, r=0):
        a, b = c.p(x0, y0), c.p(x1, y1)
        if r:
            c.d.rounded_rectangle([a, b], radius=r * S, fill=_r(f))
        else:
            c.d.rectangle([a, b], fill=_r(f))

    def cerceve(c, x0, y0, x1, y1, w, f, r=0):
        a, b = c.p(x0, y0), c.p(x1, y1)
        c.d.rounded_rectangle([a, b], radius=r * S, outline=_r(f), width=max(1, int(w * S)))

    def poly(c, pts, f):
        c.d.polygon([c.p(*q) for q in pts], fill=_r(f))

    def cizgi(c, pts, w, f):
        q = [c.p(*a) for a in pts]
        ww = max(1, int(w * S))
        c.d.line(q, fill=_r(f), width=ww, joint="curve")
        r = ww / 2
        for a in (q[0], q[-1]):
            c.d.ellipse([a[0] - r, a[1] - r, a[0] + r, a[1] + r], fill=_r(f))

    def yay(c, x, y, r, a0, a1, w, f):
        a = c.p(x, y)
        c.d.arc([a[0] - r * S, a[1] - r * S, a[0] + r * S, a[1] + r * S], a0, a1, fill=_r(f), width=max(1, int(w * S)))

    def dilim(c, x, y, r, a0, a1, f):
        a = c.p(x, y)
        c.d.pieslice([a[0] - r * S, a[1] - r * S, a[0] + r * S, a[1] + r * S], a0, a1, fill=_r(f))

    def yazi(c, x, y, metin, boyut, f, anton=False):
        font = E.anton(int(boyut * S)) if anton else E.kalin(int(boyut * S))
        c.d.text(c.p(x, y), metin, font=font, fill=_r(f), anchor="mm")


NESNELER = {}
EK_ELEMAN = {}          # cizim_ek.py: harita, zaman gibi dogrudan sahneye cizilen ogeler


def nesne(*adlar):
    def sar(fn):
        for a in adlar:
            NESNELER[a] = fn
        return fn
    return sar


# ================================================================ KURUMLAR / YERLER

@nesne("banka")
def n_banka(c, t, p):
    c.elips(0, 138, 150, 11, (0, 0, 0, 70))
    c.rect(-135, 112, 135, 130, (206, 200, 184), 4)
    c.rect(-115, 94, 115, 114, (220, 214, 198), 4)
    c.rect(-100, -62, 100, 96, KREM)
    c.rect(-124, -78, 124, -60, KALTIN, 4)
    c.poly([(-124, -78), (0, -150), (124, -78)], ALTIN)
    c.poly([(-92, -84), (0, -130), (92, -84)], KALTIN)
    c.elips(0, -100, 17, 17, (14, 28, 22))
    c.yazi(0, -99, p.get("sembol", "$"), 24, ALTIN)
    for x in (-78, -34, 34, 78):
        c.rect(x - 11, -60, x + 11, 96, (248, 244, 232), 3)
        c.rect(x - 14, -60, x + 14, -50, (214, 208, 192), 2)
        c.rect(x - 14, 86, x + 14, 96, (214, 208, 192), 2)
    c.rect(-24, 20, 24, 96, (34, 28, 24), 6)
    c.rect(-19, 25, 19, 96, (150, 104, 48), 4)


@nesne("bina")
def n_bina(c, t, p):
    renk = p.get("renk") or (76, 96, 130)
    c.elips(0, 150, 90, 9, (0, 0, 0, 70))
    c.rect(-62, -150, 62, 148, renk, 6)
    c.rect(-62, -150, 62, -136, tuple(min(255, v + 30) for v in renk), 6)
    rnd = random.Random(5)
    for r_ in range(8):
        for k in range(4):
            x, y = -46 + k * 31, -118 + r_ * 33
            acik = rnd.random() < 0.55
            c.rect(x - 10, y - 10, x + 10, y + 10, (255, 224, 130) if acik else (36, 48, 66), 3)
    c.rect(-14, 118, 14, 148, (30, 36, 48), 3)
    c.cizgi([(0, -150), (0, -176)], 4, GRI)


@nesne("fabrika")
def n_fabrika(c, t, p):
    c.elips(0, 130, 150, 9, (0, 0, 0, 70))
    c.rect(-140, -10, 140, 128, (122, 130, 146), 4)
    for k in range(3):
        x = -140 + k * 94
        c.poly([(x, -10), (x, -56), (x + 94, -10)], (150, 158, 174))
    c.rect(86, -140, 120, -10, (104, 112, 126), 3)
    for k in range(3):                # duman
        u = (t * 0.5 + k / 3.0) % 1
        c.elips(103 + math.sin(u * 5 + k) * 10 + u * 20, -150 - u * 70, 12 + u * 16, 11 + u * 14, (200, 205, 214, int(190 * (1 - u))))
    for k in range(4):
        c.rect(-120 + k * 62, 22, -86 + k * 62, 58, (255, 224, 130), 3)
    c.rect(-24, 84, 24, 128, (60, 66, 80), 3)


@nesne("dukkan", "market")
def n_dukkan(c, t, p):
    c.elips(0, 130, 150, 9, (0, 0, 0, 70))
    c.rect(-130, -20, 130, 128, KREM, 4)
    for k in range(8):
        c.poly([(-136 + k * 34, -76), (-102 + k * 34, -76), (-96 + k * 34, -20), (-142 + k * 34, -20)],
               KIRMIZI if k % 2 == 0 else BEYAZ)
    c.rect(-136, -90, 136, -72, (180, 60, 52), 5)
    c.rect(-100, 10, -20, 80, (170, 214, 230), 4)
    c.rect(20, 14, 100, 128, (120, 84, 50), 4)
    c.elips(88, 76, 5, 5, ALTIN)


@nesne("ev")
def n_ev(c, t, p):
    c.elips(0, 130, 120, 9, (0, 0, 0, 70))
    c.rect(-100, -10, 100, 128, KREM, 3)
    c.poly([(-128, -6), (0, -110), (128, -6)], (190, 84, 68))
    c.rect(-72, 22, -26, 66, (170, 214, 230), 3)
    c.rect(26, 40, 76, 128, (120, 84, 50), 3)
    c.rect(62, -90, 84, -36, (150, 70, 56), 2)


@nesne("araba")
def n_araba(c, t, p):
    c.elips(0, 112, 130, 9, (0, 0, 0, 70))
    c.poly([(-84, 20), (-52, -42), (52, -42), (94, 20)], (60, 130, 200))
    c.rect(-132, 18, 132, 100, (60, 130, 200), 18)
    c.poly([(-68, 14), (-46, -30), (-6, -30), (-6, 14)], (170, 214, 230))
    c.poly([(8, 14), (8, -30), (46, -30), (76, 14)], (170, 214, 230))
    c.rect(118, 34, 134, 54, (255, 222, 120), 4)
    c.rect(-134, 40, -120, 58, (226, 72, 61), 4)
    for wx in (-78, 80):
        c.elips(wx, 100, 32, 32, (28, 30, 36))
        c.elips(wx, 100, 15, 15, GRI)


@nesne("kasa")
def n_kasa(c, t, p):
    c.elips(0, 138, 120, 9, (0, 0, 0, 70))
    c.rect(-105, -120, 105, 130, (96, 106, 118), 12)
    c.rect(-92, -107, 92, 117, (126, 136, 148), 8)
    c.elips(14, 0, 52, 52, (70, 78, 90))
    c.elips(14, 0, 40, 40, (176, 184, 196))
    c.elips(14, 0, 10, 10, (70, 78, 90))
    for k in range(8):
        a = k * math.pi / 4
        c.cizgi([(14 + 30 * math.cos(a), 30 * math.sin(a)), (14 + 38 * math.cos(a), 38 * math.sin(a))], 3, (70, 78, 90))
    c.cizgi([(14, 0), (14 + 26 * math.cos(t * 1.3), 26 * math.sin(t * 1.3))], 4, ALTIN)
    c.rect(-88, -30, -70, 30, (70, 78, 90), 4)


@nesne("kilit")
def n_kilit(c, t, p):
    acik = p.get("acik")
    c.yay(0, -34 if not acik else -62, 46, 180, 360, 20, GRI)
    if not acik:
        c.rect(-46, -36, -26, -16, GRI)
        c.rect(26, -36, 46, -16, GRI)
    else:
        c.rect(26, -66, 46, -44, GRI)
    c.rect(-76, -20, 76, 98, ALTIN, 14)
    c.rect(-76, 62, 76, 98, KALTIN, 14)
    c.elips(0, 26, 13, 13, (60, 44, 20))
    c.rect(-4, 30, 4, 62, (60, 44, 20))


@nesne("dunya")
def n_dunya(c, t, p):
    c.elips(0, 0, 130, 130, (46, 110, 190))
    for cx, cy, rx, ry in ((-40, -30, 44, 30), (50, 20, 40, 46), (-10, 70, 30, 24)):
        c.elips(cx, cy, rx, ry, (80, 180, 110))
    c.halka(0, 0, 130, 5, (200, 230, 255))
    c.yay(0, 0, 130, 100 + t * 20, 260 + t * 20, 3, (200, 230, 255, 160))


# ================================================================ PARA / FINANS

@nesne("para", "banknot")
def n_para(c, t, p):
    s = p.get("sembol", "$")
    c.rect(-120, -64, 120, 64, (88, 196, 120), 10)
    c.cerceve(-108, -52, 108, 52, 3, (180, 238, 196), 6)
    c.elips(0, 0, 38, 38, (60, 150, 90))
    c.yazi(0, 2, s, 46, (220, 250, 228))
    c.elips(-84, 0, 10, 10, (60, 150, 90))
    c.elips(84, 0, 10, 10, (60, 150, 90))


@nesne("para_yigini")
def n_yigin(c, t, p):
    for k in range(5):
        y = 70 - k * 26
        c.rect(-110, y - 14, 110, y + 14, (88, 196, 120), 6)
        c.rect(-110, y - 3, 110, y + 3, (60, 150, 90))
        c.rect(-26, y - 14, 26, y + 14, (120, 214, 146), 4)
    c.yazi(0, -66, p.get("sembol", "$"), 40, (220, 250, 228))


@nesne("altin", "coin")
def n_altin(c, t, p):
    n = int(p.get("adet", 3))
    for k in range(n):
        y = 100 - k * 34
        c.elips(0, y + 12, 96, 30, KALTIN)
        c.rect(-96, y - 6, 96, y + 12, KALTIN)
        c.elips(0, y - 6, 96, 30, ALTIN)
        c.elips(0, y - 6, 70, 20, (245, 208, 110))
    c.yazi(0, 100 - (n - 1) * 34 - 6, p.get("sembol", "$"), 30, KALTIN)


@nesne("kart")
def n_kart(c, t, p):
    renk = p.get("renk") or (60, 86, 170)
    c.rect(-130, -80, 130, 80, renk, 16)
    c.rect(-130, -44, 130, -8, (24, 30, 44))
    c.rect(-104, 16, -62, 52, ALTIN, 6)
    c.cizgi([(-104, 34), (-62, 34)], 2, KALTIN)
    for k in range(4):
        c.rect(-30 + k * 38, 28, -4 + k * 38, 36, (220, 226, 240), 2)
    c.elips(96, 52, 14, 14, (240, 90, 70))
    c.elips(110, 52, 14, 14, (255, 180, 50, 200))


@nesne("etiket")
def n_etiket(c, t, p):
    m = str(p.get("metin", "99"))
    ex = min(110, 15 * max(0, len(m) - 5))        # uzun yazida etiket genisler
    c.poly([(-120, 0), (-70, -66), (110 + ex, -66), (110 + ex, 66), (-70, 66)], p.get("renk") or KIRMIZI)
    c.elips(-78, 0, 12, 12, (30, 22, 20))
    boyut = 64 if len(m) <= 5 else max(40, 64 * 5.6 / len(m) + 10)
    c.yazi(18 + ex / 2, 2, m, boyut, BEYAZ, anton=True)


@nesne("sepet")
def n_sepet(c, t, p):
    c.cizgi([(-130, -90), (-100, -90), (-60, 50), (80, 50), (110, -30), (-80, -30)], 10, GRI)
    c.poly([(-84, -30), (110, -30), (84, 40), (-62, 40)], (190, 198, 210))
    c.elips(-40, 86, 17, 17, (60, 66, 80))
    c.elips(60, 86, 17, 17, (60, 66, 80))
    for k in range(3):
        c.cizgi([(-50 + k * 50, -24), (-40 + k * 46, 34)], 4, (150, 158, 172))


@nesne("grafik_yukari", "grafik_asagi", "grafik")
def n_grafik(c, t, p):
    asagi = p.get("yon") == "asagi" or p.get("_ad") == "grafik_asagi"
    renk = KIRMIZI if asagi else YESIL
    c.rect(-140, -110, 140, 110, (22, 40, 34), 12)
    for k in range(4):
        c.cizgi([(-124, -80 + k * 48), (124, -80 + k * 48)], 2, (44, 66, 58))
    veri = p.get("veri") or ([0.78, 0.7, 0.55, 0.6, 0.38, 0.2, 0.08] if asagi else [0.1, 0.22, 0.18, 0.4, 0.46, 0.7, 0.9])
    oran = sinir(t / 1.1)
    oran = cikis(oran)
    n = len(veri)
    pts = [(-120 + k * 240 / (n - 1), 90 - veri[k] * 170) for k in range(n)]
    ust = []
    toplam = oran * (n - 1)
    for k in range(n):
        if k <= toplam:
            ust.append(pts[k])
        else:
            a, b = pts[k - 1], pts[k]
            f = toplam - (k - 1)
            if f > 0:
                ust.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
            break
    if len(ust) >= 2:
        c.cizgi(ust, 9, renk)
        x, y = ust[-1]
        c.elips(x, y, 13, 13, BEYAZ)
        c.elips(x, y, 8, 8, renk)


@nesne("sutun")
def n_sutun(c, t, p):
    c.rect(-140, -110, 140, 110, (22, 40, 34), 12)
    veri = p.get("veri") or [0.3, 0.5, 0.42, 0.72, 0.95]
    n = len(veri)
    w = 220 / n
    for k, v in enumerate(veri):
        o = cikis(sinir((t - k * 0.12) / 0.6))
        h = v * 170 * o
        x0 = -110 + k * (w + 6)
        c.rect(x0, 92 - h, x0 + w, 92, (ALTIN if k == n - 1 else (88, 130, 190)), 6)


@nesne("pasta")
def n_pasta(c, t, p):
    veri = p.get("veri") or [0.55, 0.25, 0.2]
    renkler = [ALTIN, MAVI, KIRMIZI, YESIL, MOR]
    a = -90 + 360 * (1 - cikis(sinir(t / 0.8))) * 0
    ac = sinir(t / 0.9)
    toplam = 360 * cikis(ac)
    bas = -90
    for k, v in enumerate(veri):
        son = bas + v * 360
        kes = min(son, -90 + toplam)
        if kes > bas:
            c.dilim(0, 0, 130, bas, kes, renkler[k % 5])
        bas = son
    c.elips(0, 0, 56, 56, ZEMIN)


@nesne("hedef")
def n_hedef(c, t, p):
    for r_, f in ((130, KIRMIZI), (100, BEYAZ), (70, KIRMIZI), (40, BEYAZ), (14, KIRMIZI)):
        c.elips(0, 0, r_, r_, f)
    u = cikis(sinir(t / 0.35))
    c.cizgi([(120 - 40 * (1 - u) + 0, -120 + 40 * (1 - u)), (6, -6)], 8, (90, 70, 50))
    c.poly([(126, -136), (150, -128), (136, -112)], KIRMIZI)


# ================================================================ TEKNOLOJI / DUSUNCE

@nesne("telefon")
def n_telefon(c, t, p):
    c.rect(-70, -140, 70, 140, (28, 34, 46), 22)
    c.rect(-60, -124, 60, 124, (20, 52, 46), 14)
    c.rect(-22, -134, 22, -126, (60, 70, 88), 4)
    ic = p.get("ikon", "grafik")
    if ic == "grafik":
        c.cizgi([(-40, 50), (-14, 6), (8, 26), (40, -40)], 8, YESIL)
    c.yazi(0, 88, p.get("metin", ""), 24, BEYAZ)


@nesne("laptop")
def n_laptop(c, t, p):
    c.rect(-110, -84, 110, 50, (36, 42, 56), 12)
    c.rect(-98, -72, 98, 38, (20, 52, 46), 6)
    c.poly([(-136, 56), (136, 56), (120, 82), (-120, 82)], (150, 158, 172))
    c.cizgi([(-70, 10), (-34, -22), (-4, -2), (36, -50), (70, -36)], 7, YESIL)


@nesne("beyin")
def n_beyin(c, t, p):
    renk = p.get("renk") or PEMBE
    for cx, cy, r_ in ((-58, -22, 52), (0, -50, 56), (58, -22, 52), (-48, 36, 50), (46, 36, 50), (0, 20, 54)):
        c.elips(cx, cy, r_, r_, renk)
    gol = tuple(max(0, v - 70) for v in renk)
    c.cizgi([(0, -96), (0, 60)], 5, gol)
    c.cizgi([(-62, -30), (-32, -10), (-56, 14)], 5, gol)
    c.cizgi([(62, -30), (34, -8), (56, 18)], 5, gol)
    c.rect(-18, 76, 18, 112, renk, 8)
    k = 0.5 + 0.5 * math.sin(t * 6)
    c.elips(0, -64, 7 + 3 * k, 7 + 3 * k, (255, 236, 150))


@nesne("ampul")
def n_ampul(c, t, p):
    k = 0.6 + 0.4 * math.sin(t * 5)
    for a in range(-60, 61, 30):
        r0, r1 = 104, 104 + 30 * k
        x0, y0 = r0 * math.cos(math.radians(a - 90)), r0 * math.sin(math.radians(a - 90)) - 20
        x1, y1 = r1 * math.cos(math.radians(a - 90)), r1 * math.sin(math.radians(a - 90)) - 20
        c.cizgi([(x0, y0), (x1, y1)], 7, (255, 224, 110))
    c.elips(0, -24, 74, 74, (255, 228, 120))
    c.poly([(-44, 28), (44, 28), (30, 70), (-30, 70)], (255, 228, 120))
    c.rect(-32, 70, 32, 86, GRI, 4)
    c.rect(-24, 88, 24, 104, KGRI, 4)
    c.cizgi([(-20, -10), (0, 20), (20, -10)], 5, (230, 170, 60))


@nesne("saat")
def n_saat(c, t, p):
    c.elips(0, 0, 124, 124, KGRI)
    c.elips(0, 0, 112, 112, BEYAZ)
    for k in range(12):
        a = k * math.pi / 6
        c.cizgi([(94 * math.cos(a), 94 * math.sin(a)), (106 * math.cos(a), 106 * math.sin(a))], 4, KGRI)
    h = t * 1.8
    c.cizgi([(0, 0), (60 * math.sin(h / 12), -60 * math.cos(h / 12))], 9, KOYU)
    c.cizgi([(0, 0), (92 * math.sin(h), -92 * math.cos(h))], 6, KIRMIZI)
    c.elips(0, 0, 9, 9, KOYU)


@nesne("takvim")
def n_takvim(c, t, p):
    c.rect(-110, -100, 110, 110, BEYAZ, 14)
    c.rect(-110, -100, 110, -44, KIRMIZI, 14)
    c.rect(-110, -62, 110, -44, KIRMIZI)
    for x in (-60, 60):
        c.rect(x - 7, -120, x + 7, -80, GRI, 5)
    c.yazi(0, 34, str(p.get("metin", "7")), 96, KOYU, anton=True)
    c.yazi(0, -72, str(p.get("ay", "")), 24, BEYAZ)


@nesne("belge")
def n_belge(c, t, p):
    c.poly([(-90, -130), (50, -130), (96, -84), (96, 130), (-90, 130)], BEYAZ)
    c.poly([(50, -130), (50, -84), (96, -84)], (200, 204, 212))
    for k in range(7):
        w = 150 if k % 3 else 110
        c.rect(-66, -66 + k * 26, -66 + w, -54 + k * 26, (170, 178, 192), 3)
    c.rect(-66, -108, 10, -92, ALTIN, 3)
    if p.get("muhur", True):
        c.elips(56, 96, 22, 22, KIRMIZI)
        c.halka(56, 96, 22, 3, (255, 200, 190))


@nesne("buyutec")
def n_buyutec(c, t, p):
    c.cizgi([(40, 40), (112, 112)], 22, (120, 84, 50))
    c.halka(-14, -14, 70, 14, GRI)
    c.elips(-14, -14, 62, 62, (170, 214, 235, 120))
    c.yay(-14, -14, 44, 200, 260, 6, (255, 255, 255, 190))


@nesne("roket")
def n_roket(c, t, p):
    f = 0.7 + 0.3 * math.sin(t * 25)
    c.poly([(-26, 70), (26, 70), (0, 70 + 74 * f)], TURUNCU)
    c.poly([(-14, 70), (14, 70), (0, 70 + 44 * f)], (255, 230, 120))
    c.poly([(-48, 20), (-26, -10), (-26, 76)], KIRMIZI)
    c.poly([(48, 20), (26, -10), (26, 76)], KIRMIZI)
    c.elips(0, -10, 42, 100, BEYAZ)
    c.poly([(-42, -52), (0, -140), (42, -52)], KIRMIZI)
    c.elips(0, -14, 20, 20, (80, 150, 230))
    c.halka(0, -14, 20, 4, GRI)


@nesne("kalkan")
def n_kalkan(c, t, p):
    c.poly([(0, -130), (100, -96), (100, 10), (0, 132), (-100, 10), (-100, -96)], (70, 110, 190))
    c.poly([(0, -112), (82, -84), (82, 6), (0, 112), (-82, 6), (-82, -84)], (96, 140, 230))
    c.cizgi([(-36, 4), (-8, 34), (42, -22)], 14, BEYAZ)


@nesne("elmas")
def n_elmas(c, t, p):
    c.poly([(-90, -40), (-50, -90), (50, -90), (90, -40), (0, 110)], (90, 210, 230))
    c.poly([(-90, -40), (90, -40), (0, 110)], (60, 170, 200))
    c.poly([(-50, -90), (-26, -40), (0, -90)], (160, 236, 246))
    c.poly([(50, -90), (26, -40), (0, -90)], (130, 224, 240))
    k = 0.5 + 0.5 * math.sin(t * 6)
    c.elips(-40, -64, 6 * k + 2, 6 * k + 2, BEYAZ)


@nesne("bitki")
def n_bitki(c, t, p):
    u = cikis(sinir(t / 1.2))
    c.elips(0, 120, 70, 14, (110, 80, 54))
    c.rect(-60, 100, 60, 126, (120, 84, 50), 8)
    c.cizgi([(0, 100), (0, 100 - 150 * u)], 10, KYESIL)
    for k, (dx, dy) in enumerate(((-1, 0.55), (1, 0.8), (-1, 0.3), (1, 0.15))):
        if u > (k + 1) * 0.2:
            f = sinir((u - (k + 1) * 0.2) / 0.3)
            y = 100 - 150 * dy * u
            c.elips(dx * 38 * f, y, 36 * f, 16 * f, YESIL)


@nesne("tuzak")
def n_tuzak(c, t, p):
    k = 0.5 + 0.5 * math.sin(t * 3.2)          # ceneler acilip kapanir
    ara = 6 + 26 * k
    c.rect(-104, 56, 104, 78, (88, 94, 106), 8)
    for ust in (True, False):
        yon = -1 if ust else 1
        y0 = 52 + yon * ara
        c.dilim(0, y0, 98, 180 if ust else 0, 360 if ust else 180, (150, 158, 172))
        c.dilim(0, y0, 74, 180 if ust else 0, 360 if ust else 180, (112, 120, 134))
        for i in range(5):
            x = -80 + i * 34
            c.poly([(x, y0 + yon * 3), (x + 26, y0 + yon * 3), (x + 13, y0 - yon * 30)], (226, 230, 238))
    c.elips(0, 52, 19, 19, KIRMIZI)
    c.yazi(0, 52, "!", 24, BEYAZ, anton=True)


@nesne("carpi")
def n_carpi(c, t, p):
    c.elips(0, 0, 110, 110, KIRMIZI)
    c.cizgi([(-46, -46), (46, 46)], 22, BEYAZ)
    c.cizgi([(46, -46), (-46, 46)], 22, BEYAZ)


@nesne("tik")
def n_tik(c, t, p):
    c.elips(0, 0, 110, 110, YESIL)
    u = cikis(sinir(t / 0.4))
    pts = [(-48, 4), (-14, 38), (52, -38)]
    if u < 0.5:
        a = u / 0.5
        pts = [pts[0], (pts[0][0] + (pts[1][0] - pts[0][0]) * a, pts[0][1] + (pts[1][1] - pts[0][1]) * a)]
    else:
        a = (u - 0.5) / 0.5
        pts = [pts[0], pts[1], (pts[1][0] + (pts[2][0] - pts[1][0]) * a, pts[1][1] + (pts[2][1] - pts[1][1]) * a)]
    c.cizgi(pts, 22, BEYAZ)


@nesne("soru")
def n_soru(c, t, p):
    c.elips(0, 0, 110, 110, MAVI)
    c.yazi(0, 6, "?", 150, BEYAZ, anton=True)


@nesne("unlem", "uyari")
def n_uyari(c, t, p):
    k = 0.5 + 0.5 * math.sin(t * 8)
    c.poly([(0, -122), (124, 96), (-124, 96)], (255, 200, 50))
    c.poly([(0, -92), (98, 80), (-98, 80)], (40, 36, 28))
    c.rect(-8, -50, 8, 26, (255, 200 + int(30 * k), 50), 4)
    c.elips(0, 56, 9, 9, (255, 200, 50))


@nesne("mikrofon")
def n_mikrofon(c, t, p):
    c.rect(-34, -100, 34, 26, (120, 128, 142), 34)
    for k in range(4):
        c.cizgi([(-28, -76 + k * 20), (28, -76 + k * 20)], 3, (84, 90, 104))
    c.yay(0, 10, 56, 0, 180, 9, GRI)
    c.cizgi([(0, 66), (0, 108)], 9, GRI)
    c.cizgi([(-36, 110), (36, 110)], 9, GRI)


@nesne("konusma")
def n_konusma(c, t, p):
    c.rect(-130, -80, 130, 50, BEYAZ, 30)
    c.poly([(-50, 40), (-80, 100), (0, 40)], BEYAZ)
    m = str(p.get("metin", "..."))
    c.yazi(0, -16, m, 50 if len(m) < 8 else 34, KOYU, anton=True)


@nesne("yildiz")
def n_yildiz(c, t, p):
    pts = []
    for k in range(10):
        r_ = 120 if k % 2 == 0 else 52
        a = -math.pi / 2 + k * math.pi / 5
        pts.append((r_ * math.cos(a), r_ * math.sin(a)))
    c.poly(pts, ALTIN)


@nesne("kalp")
def n_kalp(c, t, p):
    c.elips(-40, -30, 52, 52, KIRMIZI)
    c.elips(40, -30, 52, 52, KIRMIZI)
    c.poly([(-88, -8), (88, -8), (0, 104)], KIRMIZI)


@nesne("bayrak")
def n_bayrak(c, t, p):
    c.cizgi([(-60, 130), (-60, -120)], 10, GRI)
    d = [(-60 + k * 14, -112 + math.sin(t * 6 + k * 0.7) * 6) for k in range(10)]
    ust = d + [(x, y + 100) for x, y in reversed(d)]
    c.poly(ust, p.get("renk") or KIRMIZI)


# ================================================================ INSAN

@nesne("kartopu")
def n_kartopu(c, t, p):
    c.elips(0, 8, 150, 142, (205, 222, 240))
    c.elips(-20, -10, 118, 112, (236, 244, 252))
    c.elips(-40, -34, 52, 44, (255, 255, 255))
    c.halka(0, 8, 150, 5, (150, 175, 205))
    for ax, ay in ((-70, 60), (60, 30), (30, 90), (-30, 100)):
        c.elips(ax, ay, 10, 8, (176, 196, 222))


@nesne("kisi")
def n_kisi(c, t, p):
    duygu = p.get("duygu", "normal")
    renk = tuple(p.get("renk") or GOMLEK[int(p.get("i", 0)) % len(GOMLEK)])
    ten = tuple(p.get("ten") or TENLER[int(p.get("i", 0)) % len(TENLER)])
    sallan = math.sin(t * 8)
    z = 0
    col = (50, 58, 78)
    cok = 10 if duygu == "uzgun" else 0
    if duygu in ("mutlu", "korkmus"):
        z = abs(math.sin(t * 9)) * 10
    by = 146 - z
    c.elips(0, 150, 56, 11, (0, 0, 0, 60))
    c.cizgi([(-14, by - 86), (-14, by - 6)], 18, col)
    c.cizgi([(14, by - 86), (14, by - 6)], 18, col)
    top = by - 290 + cok
    c.rect(-34, top + 70, 34, by - 80, renk, 16)
    oy = top + 92
    for yon in (-1, 1):
        if duygu == "korkmus" or duygu == "mutlu":
            el = (yon * (62 + 6 * math.sin(t * 12 + yon)), oy - 58 - 8 * math.sin(t * 11 + yon))
        elif duygu == "dusunceli" and yon == 1:
            el = (18, oy - 36)
        elif duygu == "sasirmis":
            el = (yon * 56, oy - 26)
        else:
            el = (yon * 42, oy + 56 - (8 if duygu == "uzgun" else 0))
        c.cizgi([(yon * 30, oy), el], 15, renk)
        c.elips(el[0], el[1], 10, 10, ten)
    hy = top + 40
    c.elips(0, hy, 36, 37, ten)
    gy = hy - 3
    gz = (30, 24, 22)
    if duygu == "sasirmis":
        c.elips(-12, gy, 5.5, 7, BEYAZ); c.elips(12, gy, 5.5, 7, BEYAZ)
        c.elips(-12, gy, 3, 3.5, gz); c.elips(12, gy, 3, 3.5, gz)
        c.cizgi([(-18, gy - 14), (-6, gy - 18)], 3, gz); c.cizgi([(6, gy - 18), (18, gy - 14)], 3, gz)
    else:
        c.elips(-12, gy, 4, 4.5, gz); c.elips(12, gy, 4, 4.5, gz)
    if duygu == "mutlu":
        c.yay(0, gy + 6, 16, 20, 160, 4, (90, 40, 36))
    elif duygu == "korkmus":
        c.elips(0, gy + 20, 8, 10, (80, 24, 24))
        c.cizgi([(-18, gy - 12), (-6, gy - 17)], 3, gz); c.cizgi([(6, gy - 17), (18, gy - 12)], 3, gz)
    elif duygu == "uzgun":
        c.yay(0, gy + 26, 14, 200, 340, 4, (90, 40, 36))
        c.cizgi([(-18, gy - 14), (-6, gy - 10)], 3, gz); c.cizgi([(6, gy - 10), (18, gy - 14)], 3, gz)
    elif duygu == "sasirmis":
        c.elips(0, gy + 20, 6, 8, (80, 24, 24))
    elif duygu == "dusunceli":
        c.cizgi([(-8, gy + 18), (10, gy + 16)], 4, (90, 40, 36))
        c.elips(34, hy - 62, 14, 14, BEYAZ); c.elips(52, hy - 86, 20, 20, BEYAZ)
        c.yazi(52, hy - 85, "?", 26, KOYU, anton=True)
    else:
        c.cizgi([(-10, gy + 18), (10, gy + 18)], 4, (90, 40, 36))


# ================================================================ SAHNE (kamera + birlestirici)

class Sahne:
    def __init__(s, zoom=1.0, w=SW, h=SH, k=S, cx=540, cy=520):
        s.im = Image.new("RGBA", (int(w * k), int(h * k)), (0, 0, 0, 0))
        s.d = ImageDraw.Draw(s.im)
        s.z = zoom
        s.k = k
        s.cx, s.cy = cx, cy

    def P(s, x, y):
        return ((x - s.cx) * s.z + s.cx) * s.k, ((y - s.cy) * s.z + s.cy) * s.k


_cache = {}
_arka = None


def _arka_plan():
    global _arka
    if _arka is None:
        im = Image.new("RGBA", (G, Y), ZEMIN + (255,))
        d = ImageDraw.Draw(im)
        for x in range(0, G, 90):
            d.line([(x, 0), (x, Y)], fill=IZGARA, width=1)
        for yy in range(0, Y, 90):
            d.line([(0, yy), (G, yy)], fill=IZGARA, width=1)
        _arka = im
    return _arka


def _nesne_katmani(ad, t, p):
    fn = NESNELER[ad]
    p = dict(p)
    p["_ad"] = ad
    c = Cz()
    fn(c, t, p)
    return c.im


_STATIK_DEGIL = {"fabrika", "kilit_", "grafik", "grafik_yukari", "grafik_asagi", "sutun", "pasta", "hedef", "beyin",
                 "ampul", "saat", "roket", "bitki", "tuzak", "elmas", "bayrak", "kisi", "tik", "kasa", "uyari", "unlem",
                 "dunya", "atm", "para_yagmuru"}


def eleman_ciz(s, e, t):
    tl = t - float(e.get("bas", 0.0))
    if tl < 0:
        return
    n = e["n"]
    alfa = 1.0
    son = e.get("son")
    if son is not None and t > son:
        alfa = 1 - yumusak((t - son) / 0.35)
        if alfa <= 0:
            return
    x, y = float(e.get("x", 540)), float(e.get("y", 500))
    b = float(e.get("b", 1.0))
    if e.get("n") not in ("ok", "cizgi"):
        if e.get("x2") is not None:                       # duz hareket: (x,y) -> (x2,y2)
            u_h = yumusak(tl / float(e.get("hsure", 2.0)))
            x += (float(e["x2"]) - x) * u_h
            y += (float(e.get("y2", y)) - y) * u_h
        if e.get("b2") is not None:                       # boyut degisimi: b -> b2
            b += (float(e["b2"]) - b) * yumusak(tl / float(e.get("buyu", 2.0)))
    sc, dx, dy, rot = 1.0, 0.0, 0.0, 0.0
    g = e.get("giris", "pop")
    u = tl / 0.5
    if g == "pop":
        sc = max(0.001, geri(sinir(tl / 0.5)))
        alfa *= sinir(tl / 0.12)
    elif g == "fade":
        alfa *= yumusak(tl / 0.45)
    elif g in ("sol", "sag", "yukari", "asagi"):
        k = 1 - cikis(sinir(u))
        dx = {"sol": -520, "sag": 520}.get(g, 0) * k
        dy = {"yukari": -420, "asagi": 420}.get(g, 0) * k
        alfa *= sinir(tl / 0.15)
    elif g == "dus":
        dy = -(1 - geri(sinir(tl / 0.6))) * 420
        alfa *= sinir(tl / 0.1)
    dg = e.get("dongu")
    if dg == "bob":
        dy += math.sin(tl * 4) * 9
    elif dg == "pulse":
        sc *= 1 + 0.06 * math.sin(tl * 5)
    elif dg == "sarsinti":
        dx += math.sin(tl * 61) * 6
        dy += math.cos(tl * 47) * 4
    elif dg == "salinim":
        rot = 8 * math.sin(tl * 3)
    elif dg == "don":
        rot = tl * 120
    if alfa <= 0.01 or sc <= 0.01:
        return
    p = {k: v for k, v in e.items() if k not in ("n", "x", "y", "b", "bas", "giris", "dongu", "son")}
    if n in ("ok", "cizgi"):
        _ok_ciz(s, e, tl, alfa)
        return
    if n == "yazi" or n == "sayi":
        _yazi_ciz(s, e, tl, alfa, sc, dx, dy)
        return
    if n in EK_ELEMAN:
        EK_ELEMAN[n](s, e, tl, alfa)
        return
    if n not in NESNELER:
        return
    if n in _STATIK_DEGIL:
        lay = _nesne_katmani(n, tl, p)
    else:
        key = (n, json.dumps(p, sort_keys=True, default=str))
        lay = _cache.get(key)
        if lay is None:
            lay = _nesne_katmani(n, 0.0, p)
            if len(_cache) > 400:
                _cache.clear()
            _cache[key] = lay
    if e.get("ters"):
        lay = lay.transpose(Image.FLIP_LEFT_RIGHT)
    f = b * BOY * sc * s.z * (s.k / S)
    w = max(2, int(lay.width * f))
    img = lay.resize((w, w), Image.LANCZOS) if abs(f - 1) > 0.01 else lay
    if rot:
        img = img.rotate(-rot, resample=Image.BICUBIC, expand=True)
    if alfa < 0.99:
        a = img.getchannel("A").point(lambda v: int(v * alfa))
        img = img.copy()
        img.putalpha(a)
    px, py = s.P(x + dx, y + dy)
    s.im.alpha_composite(img, (int(px - img.width / 2), int(py - img.height / 2))) if (
        -img.width < px < s.im.width + img.width and -img.height < py < s.im.height + img.height) else None


def _ok_ciz(s, e, tl, alfa):
    x0, y0 = float(e["x"]), float(e["y"])
    x1, y1 = float(e["x2"]), float(e["y2"])
    u = cikis(sinir(tl / float(e.get("sure", 0.5))))
    renk = _r(tuple(e.get("renk") or ALTIN), int(255 * alfa))
    ex, ey = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    w = float(e.get("kalinlik", 16))
    a, b = s.P(x0, y0), s.P(ex, ey)
    s.d.line([a, b], fill=renk, width=int(w * s.k * s.z))
    r = w * s.k * s.z / 2
    s.d.ellipse([a[0] - r, a[1] - r, a[0] + r, a[1] + r], fill=renk)
    if e["n"] == "ok" and u > 0.05:
        ang = math.atan2(y1 - y0, x1 - x0)
        h = w * 2.2
        tip = (ex + math.cos(ang) * h * 0.6, ey + math.sin(ang) * h * 0.6)
        l_ = (ex + math.cos(ang + 2.5) * h, ey + math.sin(ang + 2.5) * h)
        r_ = (ex + math.cos(ang - 2.5) * h, ey + math.sin(ang - 2.5) * h)
        s.d.polygon([s.P(*tip), s.P(*l_), s.P(*r_)], fill=renk)


def _yazi_ciz(s, e, tl, alfa, sc, dx, dy):
    metin = str(e.get("metin", ""))
    if e["n"] == "sayi" and e.get("bit") is not None:
        bas, bit = float(e.get("bas_deger", 0)), float(e["bit"])
        v = bas + (bit - bas) * cikis(sinir(tl / float(e.get("sayma", 1.4))))
        metin = f"{e.get('on', '')}{v:,.{int(e.get('ondalik', 0))}f}{e.get('son_ek', '')}".replace(",", ".")
    boyut = float(e.get("boyut", 90)) * sc * s.z
    f = E.anton(max(10, int(boyut * s.k)))
    renk = _r(tuple(e.get("renk") or BEYAZ), int(255 * alfa))
    x, y = s.P(float(e.get("x", 540)) + dx, float(e.get("y", 300)) + dy)
    s.d.text((x, y), metin, font=f, fill=renk, anchor="mm", stroke_width=max(1, int(4 * s.k)), stroke_fill=(3, 7, 18, int(255 * alfa)))


# ================================================================ SABLONLAR

def sablon_uret(spec, sure):
    """Hazir sablonlari eleman listesine cevirir."""
    sb = spec.get("sablon")
    ogeler = list(spec.get("ogeler", []))
    if sb == "akis":
        ad = spec.get("adimlar", [])
        n = len(ad)
        if n:
            sat = 1 if n <= 3 else 2
            per = math.ceil(n / sat)
            for i, a in enumerate(ad):
                r_, k = divmod(i, per)
                gen = min(400, 640 / (per - 1)) if per > 1 else 0
                x = 540 + (k - (per - 1) / 2) * gen
                y = 260 + r_ * 400 if sat == 2 else 400
                if sat == 1:
                    y = 480
                b = 0.9 if per <= 3 else 0.62
                el = dict(a, x=x, y=y, b=a.get("b", b), bas=0.25 + i * 0.6, giris=a.get("giris", "pop"), dongu=a.get("dongu", "bob"))
                ogeler.append(el)
                if k < per - 1:
                    ogeler.append({"n": "ok", "x": x + 150 * b + 10, "y": y, "x2": x + gen - 150 * b - 10, "y2": y,
                                   "bas": 0.55 + i * 0.6, "kalinlik": 14})
    elif sb == "karsilastir":
        sol, sag = dict(spec.get("sol", {"n": "carpi"})), dict(spec.get("sag", {"n": "tik"}))
        ogeler += [dict(sol, x=270, y=430, b=sol.get("b", 1.1), bas=0.2, giris="sol", dongu="bob"),
                   dict(sag, x=810, y=430, b=sag.get("b", 1.1), bas=0.5, giris="sag", dongu="bob"),
                   {"n": "yazi", "metin": spec.get("orta", "VS"), "x": 540, "y": 430, "boyut": 80, "bas": 0.7,
                    "renk": ALTIN, "giris": "fade"}]
    elif sb == "kalabalik":
        ad = int(spec.get("adet", 12))
        duygu = spec.get("duygu", "korkmus")
        rnd = random.Random(spec.get("tohum", 3))
        merkez = spec.get("merkez")
        if merkez:
            ogeler.append(dict(merkez, x=540, y=330, b=merkez.get("b", 1.2), bas=0.1, dongu=merkez.get("dongu", "bob")))
        for i in range(ad):
            x = 160 + (i % 6) * 150 + rnd.uniform(-30, 30)
            y = 700 + (i // 6) * 90 + rnd.uniform(-10, 10)
            ogeler.append({"n": "kisi", "i": i, "duygu": duygu, "x": x, "y": y, "b": 0.5 + 0.04 * (i // 6),
                           "bas": 0.3 + i * 0.07, "giris": "sol" if i % 2 == 0 else "sag", "dongu": None})
    return ogeler


import cizim_ek  # noqa: E402,F401  (harita, zaman ve yeni nesneler)
NESNE_ADLARI = sorted(set(NESNELER) | set(EK_ELEMAN) | {"ok", "cizgi", "yazi", "sayi"})
SABLONLAR = {"akis", "karsilastir", "kalabalik", "hucum"}


def dogrula(spec):
    """metin kontrolu: bilinmeyen nesneleri listeler."""
    eksik = []
    if spec.get("sablon") and spec["sablon"] not in SABLONLAR:
        eksik.append("sablon:" + str(spec["sablon"]))
    if spec.get("sablon") == "hucum":
        return eksik
    for e in sablon_uret(spec, 6.0):
        if e.get("n") not in NESNE_ADLARI:
            eksik.append(e.get("n"))
    return eksik


def cizim_kare(spec, t, sure, seffaf=False):
    """Tam kare (1080x1920 RGBA). seffaf=False: opak koyu zemin + sahne. seffaf=True: zemin yok, arkada hareketli klip gorunur (hafif karartma + sahne)."""
    if spec.get("sablon") == "hucum":                       # hazir 10 sn'lik "bankaya hucum" sahnesi, sahne suresine gerilir
        import cizim as C
        return C.sahne_bankaya_hucum(min(9.99, t / max(sure, 0.5) * 10.0), baslik=None)
    ogeler = sablon_uret(spec, sure)
    k = spec.get("kamera", [1.0, 1.08])
    zoom = k[0] + (k[1] - k[0]) * yumusak(t / max(sure, 0.5))
    s = Sahne(zoom)
    for e in ogeler:
        try:
            eleman_ciz(s, e, t)
        except Exception as ex:        # tek nesne bozulursa video durmasin
            if not getattr(cizim_kare, "_uyar", False):
                print(f"   UYARI: cizim ogesi cizilemedi ({e.get('n')}): {str(ex)[:80]}", flush=True)
                cizim_kare._uyar = True
    kucuk = s.im.resize((SW, SH), Image.LANCZOS)
    if seffaf:
        _kr = spec.get("karart")
        kare = Image.new("RGBA", (1080, 1920), (6, 10, 24, int(_kr) if _kr is not None else (0 if spec.get("acik") else 105)))   # klibi tamamen karartmaz: para gorunur kalir
        golge = Image.new("RGBA", kucuk.size, (0, 0, 0, 0))
        golge.putalpha(kucuk.getchannel("A").point(lambda v: int(v * 0.55)))
        kare.alpha_composite(golge.filter(ImageFilter.GaussianBlur(14)), (0, ST + 6))   # cizimin altina yumusak golge: okunurluk
        kare.alpha_composite(kucuk, (0, ST))
        return kare
    kare = _arka_plan().copy()
    kare.alpha_composite(kucuk, (0, ST))
    return kare


# ================================================================ YATAY (16:9) KARE - uzun videolar icin
YW, YH, YK = 1920, 1080, 1.5
_arka_y = None


def _arka_yatay():
    global _arka_y
    if _arka_y is None:
        im = Image.new("RGBA", (YW, YH), ZEMIN + (255,))
        d = ImageDraw.Draw(im)
        for x in range(0, YW, 90):
            d.line([(x, 0), (x, YH)], fill=IZGARA, width=1)
        for yy in range(0, YH, 90):
            d.line([(0, yy), (YW, yy)], fill=IZGARA, width=1)
        _arka_y = im
    return _arka_y


def cizim_kare_yatay(spec, t, sure):
    """1920x1080 RGB kare. Koordinatlar 1920x1080 uzerinde; altyazi alti (y>780) bos birakilmali."""
    ogeler = list(spec.get("ogeler", []))
    k = spec.get("kamera", [1.0, 1.06])
    zoom = k[0] + (k[1] - k[0]) * yumusak(t / max(sure, 0.5))
    s = Sahne(zoom, YW, YH, YK, YW / 2, 430)
    for e in ogeler:
        try:
            eleman_ciz(s, e, t)
        except Exception as ex:
            if not getattr(cizim_kare_yatay, "_uyar", False):
                print(f"   UYARI: cizim ogesi cizilemedi ({e.get('n')}): {str(ex)[:80]}", flush=True)
                cizim_kare_yatay._uyar = True
    kucuk = s.im.resize((YW, YH), Image.LANCZOS)
    kare = _arka_yatay().copy()
    kare.alpha_composite(kucuk)
    return kare.convert("RGB")


def cizim_katman_yatay(spec, t, sure):
    """1920x1080 RGBA SAYDAM katman: fotograf/klip uzerine bindirilecek cizimler (arka plan yok, yumusak golge var)."""
    ogeler = list(spec.get("ogeler", []))
    k = spec.get("kamera", [1.0, 1.04])
    zoom = k[0] + (k[1] - k[0]) * yumusak(t / max(sure, 0.5))
    s = Sahne(zoom, YW, YH, YK, YW / 2, 430)
    for e in ogeler:
        try:
            eleman_ciz(s, e, t)
        except Exception as ex:
            if not getattr(cizim_katman_yatay, "_uyar", False):
                print(f"   UYARI: cizim ogesi cizilemedi ({e.get('n')}): {str(ex)[:80]}", flush=True)
                cizim_katman_yatay._uyar = True
    kucuk = s.im.resize((YW, YH), Image.LANCZOS)
    kare = Image.new("RGBA", (YW, YH), (0, 0, 0, 0))
    yari = kucuk.resize((YW // 2, YH // 2), Image.BILINEAR)
    golge = Image.new("RGBA", yari.size, (0, 0, 0, 0))
    golge.putalpha(yari.getchannel("A").point(lambda v: int(v * 0.6)))
    golge = golge.filter(ImageFilter.GaussianBlur(7)).resize((YW, YH), Image.BILINEAR)
    kare.alpha_composite(golge, (0, 5))
    kare.alpha_composite(kucuk)
    return kare

