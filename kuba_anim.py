"""Kuba Short'u animasyonlari: yeni_video._fx_ciz icinden 'kanim' efekti olarak cagrilir.
ciz(fx, e, y, sure): fx = 1080x1920 seffaf katman, y = efektin baslangicindan beri gecen sn."""
import math
import random
from PIL import Image, ImageDraw, ImageFilter
import efektler as E
import kuba_ortak as O

SS = 2
_onbellek = {}


class Tuval:
    """Bolgesel 2x ornekleme: bolge icinde cizer, kucultup fx'e yapistirir (kenarlar puruzsuz)."""

    def __init__(self, fx, bolge=(0, 330, 1080, 1420)):
        self.fx = fx
        self.x0, self.y0, self.x1, self.y1 = bolge
        self.w, self.h = (self.x1 - self.x0), (self.y1 - self.y0)
        self.im = Image.new("RGBA", (self.w * SS, self.h * SS), (0, 0, 0, 0))

    def P(self, x, y):
        return ((x - self.x0) * SS, (y - self.y0) * SS)

    def katman(self):
        l = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
        return l, ImageDraw.Draw(l)

    def ekle(self, l, bulanik=0):
        if bulanik:
            l = l.filter(ImageFilter.GaussianBlur(bulanik * SS))
        self.im.alpha_composite(l)

    def bitir(self):
        kucuk = self.im.resize((self.w, self.h), Image.LANCZOS)
        self.fx.alpha_composite(kucuk, (self.x0, self.y0))


def _e(x):
    return E.yumusak(max(0.0, min(1.0, x)))


def _bezier(p0, p1, p2, u):
    a = (1 - u) ** 2
    b = 2 * (1 - u) * u
    c = u * u
    return (a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1])


def _yon(p0, p1, p2, u):
    d = 0.01
    a, b = _bezier(p0, p1, p2, max(0, u - d)), _bezier(p0, p1, p2, min(1, u + d))
    return math.atan2(b[1] - a[1], b[0] - a[0])


def kesikli_ok(T, p0, p1, p2, u, renk, kalin=9, dash=26, bosluk=18, uc=True, alfa=255):
    """p0->p2 egri (p1 kontrol), 0..u kismi; kesikli cizgi + ok basi."""
    l, d = T.katman()
    n = 90
    toplam = 0.0
    onceki = _bezier(p0, p1, p2, 0)
    segler = []
    for i in range(1, int(n * u) + 1):
        pt = _bezier(p0, p1, p2, i / n)
        L = math.hypot(pt[0] - onceki[0], pt[1] - onceki[1])
        segler.append((onceki, pt, toplam, L))
        toplam += L
        onceki = pt
    per = dash + bosluk
    for a, b, t0, L in segler:
        if (t0 % per) < dash:
            d.line([T.P(*a), T.P(*b)], fill=renk + (alfa,), width=kalin * SS)
    if uc and u > 0.05:
        pt = _bezier(p0, p1, p2, u)
        ang = _yon(p0, p1, p2, u)
        L = kalin * 3.6
        tip = (pt[0] + math.cos(ang) * L * 0.6, pt[1] + math.sin(ang) * L * 0.6)
        s1 = (pt[0] + math.cos(ang + 2.5) * L, pt[1] + math.sin(ang + 2.5) * L)
        s2 = (pt[0] + math.cos(ang - 2.5) * L, pt[1] + math.sin(ang - 2.5) * L)
        d.polygon([T.P(*tip), T.P(*s1), T.P(*s2)], fill=renk + (alfa,))
    T.ekle(l)
    return _bezier(p0, p1, p2, u)


def duz_ok(T, p0, p1, renk, kalin=22, alfa=255, bas=1.0):
    """Dolu kalin ok (p0 -> p1)."""
    l, d = T.katman()
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    hb = kalin * 2.6
    govde_son = (p0[0] + math.cos(ang) * max(0, L - hb), p0[1] + math.sin(ang) * max(0, L - hb))
    d.line([T.P(*p0), T.P(*govde_son)], fill=renk + (alfa,), width=int(kalin * SS))
    n = (-math.sin(ang), math.cos(ang))
    a = (govde_son[0] + n[0] * hb * 0.75, govde_son[1] + n[1] * hb * 0.75)
    b = (govde_son[0] - n[0] * hb * 0.75, govde_son[1] - n[1] * hb * 0.75)
    d.polygon([T.P(*a), T.P(*b), T.P(*p1)], fill=renk + (alfa,))
    T.ekle(l)


def _bomba_sprite():
    if "bomba" in _onbellek:
        return _onbellek["bomba"]
    s = 4
    w, h = 64 * s, 26 * s
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10 * s, 3 * s, 52 * s, 23 * s), radius=10 * s, fill=(70, 78, 96, 255), outline=(14, 18, 28, 255), width=2 * s)
    d.polygon([(52 * s, 3 * s), (64 * s, 13 * s), (52 * s, 23 * s)], fill=(214, 60, 52, 255), outline=(14, 18, 28, 255))
    d.polygon([(10 * s, 3 * s), (0, 0), (4 * s, 13 * s), (0, 26 * s), (10 * s, 23 * s)], fill=(160, 168, 186, 255), outline=(14, 18, 28, 255))
    d.rectangle((26 * s, 3 * s, 29 * s, 23 * s), fill=(255, 205, 64, 255))
    d.rectangle((34 * s, 3 * s, 37 * s, 23 * s), fill=(255, 205, 64, 255))
    d.rounded_rectangle((14 * s, 5 * s, 48 * s, 9 * s), radius=2 * s, fill=(200, 208, 224, 150))
    sp = im.resize((64 * 2, 26 * 2), Image.LANCZOS)
    _onbellek["bomba"] = sp
    return sp


def bomba_ciz(T, x, y, ang, olcek=1.0):
    sp = _bomba_sprite()
    w = int(sp.width * olcek)
    h = int(sp.height * olcek)
    sp2 = sp.resize((w, h), Image.LANCZOS).rotate(-math.degrees(ang), resample=Image.BICUBIC, expand=True)
    px, py = T.P(x, y)
    T.im.alpha_composite(sp2, (int(px - sp2.width / 2), int(py - sp2.height / 2)))


def patlama(T, cx, cy, y, boyut=1.0, sure=1.3, tohum=1):
    if y < 0 or y > sure:
        return
    p = y / sure
    rnd = random.Random(tohum)
    # parlama
    l, d = T.katman()
    fl = _e(p / 0.25) * (1 - _e((p - 0.25) / 0.5))
    for k, (r, rn, a) in enumerate([(120, (255, 120, 20), 90), (78, (255, 175, 40), 160), (44, (255, 230, 120), 230), (22, (255, 255, 235), 255)]):
        rr = r * boyut * (0.35 + 0.65 * _e(p / 0.35))
        al = int(a * fl)
        if al > 0:
            x, yy = T.P(cx, cy)
            d.ellipse((x - rr * SS, yy - rr * SS, x + rr * SS, yy + rr * SS), fill=rn + (al,))
    T.ekle(l, bulanik=6)
    # soksa halkasi
    l, d = T.katman()
    rr = 190 * boyut * _e(p / 0.7)
    al = int(230 * (1 - _e(p / 0.85)))
    if al > 0:
        x, yy = T.P(cx, cy)
        d.ellipse((x - rr * SS, yy - rr * SS * 0.62, x + rr * SS, yy + rr * SS * 0.62), outline=(255, 235, 200, al), width=int((7 - 4 * p) * SS))
    T.ekle(l)
    # kivilcimlar
    l, d = T.katman()
    for i in range(18):
        ang = rnd.uniform(0, 2 * math.pi)
        hiz = rnd.uniform(90, 230) * boyut
        t1 = min(1.0, p * 1.2)
        r1 = hiz * _e(t1)
        r0 = hiz * _e(max(0, t1 - 0.12))
        yer = lambda r: (cx + math.cos(ang) * r, cy + math.sin(ang) * r * 0.8 + 70 * p * p * boyut)
        a1, a0 = yer(r1), yer(r0)
        al = int(255 * (1 - _e((p - 0.3) / 0.7)))
        if al > 0:
            d.line([T.P(*a0), T.P(*a1)], fill=(255, rnd.randint(150, 220), 60, al), width=int(5 * SS))
    T.ekle(l)
    # duman
    l, d = T.katman()
    for i in range(7):
        ox = rnd.uniform(-34, 34) * boyut
        t1 = _e((p - 0.12 - i * 0.04) / 0.8)
        if t1 <= 0:
            continue
        r = (22 + 30 * t1) * boyut
        x, yy = T.P(cx + ox, cy - 20 * boyut - 120 * t1 * boyut)
        al = int(150 * (1 - t1) + 20)
        d.ellipse((x - r * SS, yy - r * SS, x + r * SS, yy + r * SS), fill=(40, 40, 46, al))
    T.ekle(l, bulanik=5)


def ates_parilti(T, cx, cy, y, boyut=1.0):
    """Vurulan yerde suren titrek ates parlamasi."""
    l, d = T.katman()
    tit = 0.82 + 0.18 * math.sin(y * 17) * math.sin(y * 7.3 + 1)
    x, yy = T.P(cx, cy)
    for r, rn, a in [(92, (255, 90, 20), 70), (56, (255, 150, 30), 110), (26, (255, 215, 90), 160)]:
        rr = r * boyut * tit
        d.ellipse((x - rr * SS, yy - rr * SS, x + rr * SS, yy + rr * SS), fill=rn + (a,))
    T.ekle(l, bulanik=7)


def nabiz_halka(T, cx, cy, y, renk=O.KIRMIZI, r0=26, r1=92, periyot=1.2):
    p = (y % periyot) / periyot
    l, d = T.katman()
    x, yy = T.P(cx, cy)
    r = r0 + (r1 - r0) * p
    al = int(230 * (1 - p))
    d.ellipse((x - r * SS, yy - r * SS, x + r * SS, yy + r * SS), outline=renk + (al,), width=int(6 * SS))
    d.ellipse((x - 14 * SS, yy - 14 * SS, x + 14 * SS, yy + 14 * SS), fill=renk + (255,), outline=(255, 255, 255, 255), width=3 * SS)
    T.ekle(l)


def etiket_cipi(fx, xy, satirlar, renk=O.KIRMIZI, boyut=40, alfa=1.0, ters=False):
    """Yuvarlak koseli etiket (merkez xy)."""
    f = E.anton(boyut)
    d0 = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    w = int(max(d0.textlength(s, font=f) for s in satirlar)) + 52
    lh = int(boyut * 1.18)
    h = lh * len(satirlar) + 30
    im = Image.new("RGBA", (w + 12, h + 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 10, w + 8, h + 10), radius=18, fill=(0, 0, 0, 120))
    d.rounded_rectangle((2, 2, w, h), radius=18, fill=renk + (255,), outline=(255, 255, 255, 255), width=3)
    for i, s in enumerate(satirlar):
        d.text((w // 2 + 1, 15 + lh // 2 + i * lh), s, font=f, fill=(255, 255, 255, 255), anchor="mm")
    if alfa < 0.999:
        im.putalpha(im.getchannel("A").point(lambda v: int(v * alfa)))
    fx.alpha_composite(im, (int(xy[0] - im.width / 2), int(xy[1] - im.height / 2)))


def sahne_bayrak(fx, ulke, xy, y, bas=0.0, w=150, h=100):
    g = E.geri((y - bas) / 0.45)
    if g <= 0:
        return
    c = O.bayrak_cip(ulke, w, h)
    k = max(0.2, g)
    c = c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS)
    c.putalpha(c.getchannel("A").point(lambda v: int(v * E.sinir(g))))
    fx.alpha_composite(c, (int(xy[0] - c.width / 2), int(xy[1] - c.height / 2)))


# ------------------------------------------------------------------ sahneler

def anim_bomba(fx, e, y, sure):
    T = Tuval(fx, (0, 330, 1080, 1330))
    hv = O.proj(*O.HAVANA)
    bayrak = (560, 610)
    sahne_bayrak(fx, "abd", bayrak, y, 0.0)
    b0 = float(e.get("bomba_bas", 0.5))
    hedefler = [(hv[0] - 20, hv[1] + 6), (hv[0] + 12, hv[1] - 8), (hv[0] + 34, hv[1] + 14)]
    ilk_vurus = None
    for i, hd in enumerate(hedefler):
        bas = b0 + 0.5 * i
        ucus = 0.95
        if y < bas:
            continue
        uu = (y - bas) / ucus
        if uu < 1:
            p0 = (bayrak[0] - 30, bayrak[1] + 50)
            p2 = hd
            p1 = ((p0[0] + p2[0]) / 2 + 60, (p0[1] + p2[1]) / 2 - 230)
            l, d = T.katman()
            for k in range(14):
                uk = uu - k * 0.028
                if uk < 0:
                    break
                pt = _bezier(p0, p1, p2, uk)
                r = (15 - k * 0.9)
                if r > 0:
                    x, yy = T.P(*pt)
                    d.ellipse((x - r * SS, yy - r * SS, x + r * SS, yy + r * SS), fill=(255, 150 + k * 4, 40, max(0, 210 - k * 15)))
            T.ekle(l, bulanik=2)
            pt = _bezier(p0, p1, p2, uu)
            bomba_ciz(T, pt[0], pt[1], _yon(p0, p1, p2, uu), olcek=2.3 - 0.4 * uu)
        else:
            if ilk_vurus is None:
                ilk_vurus = bas + ucus
            patlama(T, hd[0], hd[1], y - (bas + ucus), boyut=1.0 + 0.1 * i, sure=1.3, tohum=3 + i)
    if ilk_vurus is not None and y > ilk_vurus:
        ates_parilti(T, hv[0], hv[1], y - ilk_vurus, 1.0)
        nabiz_halka(T, hv[0], hv[1], y - ilk_vurus)
    T.bitir()
    if ilk_vurus is not None and y > ilk_vurus + 0.2:
        etiket_cipi(fx, (hv[0] - 10, hv[1] + 112), ["HAVANA LİMANI"], renk=O.KIRMIZI, boyut=44, alfa=_e((y - ilk_vurus - 0.2) / 0.35))


def anim_mesafe(fx, e, y, sure):
    T = Tuval(fx, (0, 330, 1080, 1330))
    kw = O.proj(*O.KEYWEST)
    kb = (kw[0], O.proj(0, 23.1)[1] - 12)
    u = _e(y / 0.7)
    if u > 0:
        l, d = T.katman()
        d.line([T.P(kw[0] - 62, kw[1] + 16), T.P(kw[0] - 62, kw[1] + 16 + (kb[1] - kw[1] - 16) * u)], fill=(255, 255, 255, 220), width=5 * SS)
        T.ekle(l)
    T.bitir()
    if u > 0.9:
        etiket_cipi(fx, (kw[0] - 140, (kw[1] + kb[1]) / 2 + 8), ["≈ 145 KM"], renk=(34, 70, 140), boyut=36, alfa=_e((y - 0.6) / 0.3))


def anim_misilleme(fx, e, y, sure):
    T = Tuval(fx, (0, 330, 1080, 1330))
    hv = O.proj(*O.HAVANA)
    kw = O.proj(*O.KEYWEST)
    mi = O.proj(*O.MIAMI)
    sahne_bayrak(fx, "kuba", (hv[0] - 120, hv[1] - 96), y, 0.0)
    sahne_bayrak(fx, "abd", (560, 610), y, 0.0)
    nabiz_halka(T, hv[0], hv[1], y)
    u1 = _e((y - 0.7) / 1.1)
    u2 = _e((y - 1.0) / 1.2)
    if u1 > 0:
        kesikli_ok(T, hv, (hv[0] + 10, hv[1] - 120), (kw[0] - 10, kw[1] + 22), u1, O.KIRMIZI, kalin=12)
    if u2 > 0:
        kesikli_ok(T, hv, (hv[0] + 230, hv[1] - 150), (mi[0] - 14, mi[1] + 28), u2, O.KIRMIZI, kalin=12)
    if u1 >= 0.999:
        # varis noktasinda soru isareti
        l, d = T.katman()
        for pt in (kw, mi):
            x, yy = T.P(pt[0], pt[1] + 8)
            r = 36 * SS
            d.ellipse((x - r, yy - r, x + r, yy + r), outline=O.KIRMIZI + (255,), width=7 * SS)
        T.ekle(l)
    T.bitir()
    if y > 0.3:
        etiket_cipi(fx, (540, 440), ["KÜBA KARŞILIK VERİRSE?"], renk=O.KIRMIZI, boyut=58, alfa=_e((y - 0.3) / 0.4))
    if u1 >= 0.999:
        for pt in (kw, mi):
            E.yazi(ImageDraw.Draw(fx), (pt[0], pt[1] + 8), "?", E.anton(46), O.KIRMIZI, "mm", 5)


def anim_karsi(fx, e, y, sure):
    """ABD'nin 'cok daha sert' karsi saldirisi: kalin altin ok + buyuk patlama."""
    T = Tuval(fx, (0, 330, 1080, 1330))
    hv = O.proj(*O.HAVANA)
    ab = (560, 650)
    u = _e(y / 0.7)
    if u > 0:
        p1 = (ab[0] + (hv[0] - ab[0]) * u, ab[1] + 40 + (hv[1] - ab[1] - 90) * u)
        duz_ok(T, (ab[0] - 40, ab[1] + 30), p1, (255, 196, 42), kalin=30)
    if y > 0.65:
        patlama(T, hv[0], hv[1], y - 0.65, boyut=2.0, sure=1.5, tohum=11)
        patlama(T, hv[0] - 70, hv[1] + 30, y - 0.95, boyut=1.5, sure=1.4, tohum=12)
        patlama(T, hv[0] + 80, hv[1] - 20, y - 1.15, boyut=1.5, sure=1.4, tohum=13)
    if y > 1.4:
        ates_parilti(T, hv[0], hv[1], y - 1.4, 1.6)
    T.bitir()
    if y > 0.7:
        etiket_cipi(fx, (540, 1250), ["ÇOK DAHA SERT SALDIRI"], renk=(176, 30, 40), boyut=56, alfa=_e((y - 0.7) / 0.35))


# ---- Hurmuz boğazı (hurmuz.png 0.9 olcekte y=340'ta): gorsel koordinati -> kare koordinati
def hz(x, y):
    return (0.9 * x, 340 + 0.9 * y)


HURMUZ_YOL = [hz(260, 400), hz(420, 480), hz(560, 550), hz(680, 598), hz(790, 660), hz(900, 745), hz(1010, 830)]


def _spline(pts, u):
    n = len(pts) - 1
    f = max(0.0, min(0.9999, u)) * n
    i = int(f)
    t = f - i
    p0 = pts[max(0, i - 1)]
    p1 = pts[i]
    p2 = pts[i + 1]
    p3 = pts[min(n, i + 2)]
    return tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t ** 3) for k in range(2))


def anim_hurmuz(fx, e, y, sure):
    kapan = float(e.get("kapanma", 3.2))
    T = Tuval(fx, (0, 300, 1080, 1440))
    bogaz = hz(680, 598)
    l, d = T.katman()
    n = 7
    for k in range(n):
        if y < kapan:
            u = ((y * 0.30) + k / n) % 1.0
            al = 1.0
        else:
            uc = ((kapan * 0.30) + k / n) % 1.0
            if uc >= 0.5:
                u = min(0.999, uc + 0.30 * (y - kapan))
                al = max(0.0, 1 - (y - kapan) / 0.7)
            else:
                u = min(uc + 0.30 * (y - kapan), 0.46 - 0.04 * k)
                u = max(u, uc)
                al = 1.0
        if al <= 0:
            continue
        for iz in range(6):
            uu = u - iz * 0.012
            if uu < 0:
                break
            q = _spline(HURMUZ_YOL, uu)
            x, yy = T.P(*q)
            r = (12 - iz * 1.5) * SS
            d.ellipse((x - r, yy - r, x + r, yy + r), fill=(255, 190, 40, int(max(0, 220 - iz * 38) * al)))
    T.ekle(l, bulanik=1)
    T.bitir()
    nb = (y % 1.1) / 1.1
    dd = ImageDraw.Draw(fx)
    if y > 0.2:
        r = 40 + 60 * nb
        dd.ellipse((bogaz[0] - r, bogaz[1] - r, bogaz[0] + r, bogaz[1] + r), outline=O.KIRMIZI + (int(230 * (1 - nb)),), width=6)
    if y >= kapan:
        g = E.geri((y - kapan) / 0.4)
        s_ = 46 * min(1.0, g)
        T2 = Tuval(fx, (0, 300, 1080, 1440))
        l, d = T2.katman()
        for sg in (1, -1):
            d.line([T2.P(bogaz[0] - s_, bogaz[1] - s_ * sg), T2.P(bogaz[0] + s_, bogaz[1] + s_ * sg)], fill=O.KIRMIZI + (255,), width=18 * SS)
        T2.ekle(l)
        T2.bitir()
        etiket_cipi(fx, (540, 440), ["BOĞAZ KAPANIRSA?"], renk=O.KIRMIZI, boyut=58, alfa=_e((y - kapan) / 0.4))
    fg = float(e.get("fiyat", kapan + 2.0))
    if y >= fg:
        etiket_cipi(fx, (540, 1345), ["PETROL 150 $'A ÇIKABİLİR?"], renk=(176, 30, 40), boyut=48, alfa=_e((y - fg) / 0.4))


def anim_gemiler(fx, e, y, sure):
    """TRT haritasindaki gemi yogunlugu: dairelerle vurgu + etiket."""
    T = Tuval(fx, (0, 300, 1080, 1440))
    l, d = T.katman()
    for (cx, cy, rx, ry, bas) in e.get("daireler", []):
        g = _e((y - bas) / 0.5)
        if g <= 0:
            continue
        x, yy = T.P(cx, cy)
        a = 255
        d.ellipse((x - rx * g * SS, yy - ry * g * SS, x + rx * g * SS, yy + ry * g * SS), outline=(255, 224, 0, a), width=7 * SS)
    T.ekle(l)
    T.bitir()
    if y > 0.2:
        etiket_cipi(fx, (540, 440), ["HER NOKTA BİR GEMİ"], renk=(33, 99, 214), boyut=54, alfa=_e((y - 0.2) / 0.4))


def anim_etiket(fx, e, y, sure):
    g = E.geri(y / 0.45)
    if g <= 0:
        return
    im = Image.new("RGBA", (700, 120), (0, 0, 0, 0))
    O.ad_etiketi(im, (6, 4), e.get("isim", ""), e.get("rol", ""))
    im = im.crop(im.getbbox())
    im.putalpha(im.getchannel("A").point(lambda v: int(v * E.sinir(g))))
    x, yy = e.get("xy", [60, 1340])
    fx.alpha_composite(im, (int(x - 60 * (1 - E.sinir(g))), int(yy)))


FONKS = {"etiket": anim_etiket, "bomba": anim_bomba, "mesafe": anim_mesafe, "misilleme": anim_misilleme, "karsi": anim_karsi, "hurmuz": anim_hurmuz, "gemiler": anim_gemiler}


def ciz(fx, e, y, sure):
    f = FONKS.get(e.get("ad"))
    if f:
        f(fx, e, y, sure)


def sesler(e):
    """kanim efektine bagli ses olaylari: [(goreli_sn, ad, seviye)]"""
    ad = e.get("ad")
    if ad == "bomba":
        b0 = float(e.get("bomba_bas", 0.5))
        return [(b0 - 0.05, "whoosh", 0.8)] + [(b0 + 0.95 + 0.5 * i, "vurus", 1.0) for i in range(3)]
    if ad == "karsi":
        return [(0.0, "whoosh", 0.9), (0.65, "vurus", 1.0), (0.95, "vurus", 0.9), (1.15, "vurus", 0.9)]
    if ad == "misilleme":
        return [(0.7, "whoosh", 0.55), (1.0, "whoosh", 0.55)]
    if ad == "hurmuz":
        return [(float(e.get("kapanma", 3.2)), "vurus", 0.9)]
    if ad == "gemiler":
        return [(0.2, "pop", 0.8)]
    return []
