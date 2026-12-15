"""Ek cizimler: gercek ulke haritasi (hareketli rota oklari), zaman cizgisi ve konuya ozel yeni nesneler.

cizim_lib sonunda ice aktarilir. Kullanim (metinler/uzun json):
  {"n": "harita", "kutu": [x, y, genislik, yukseklik], "bolge": [lon0, lat0, lon1, lat1],
   "bolge2": [...], "gecis": 4.0,                     # istege bagli: kamera yavasca baska bolgeye kayar
   "vurgu": [{"ulke": "792", "renk": [255,196,46], "bas": 0.3, "etiket": "TÜRKİYE", "yer": [35, 39]}],
   "rotalar": [{"a": [28.9, 41.0], "b": [19.8, 41.3], "bas": 1.0, "sure": 1.8, "renk": [226,72,61],
                "etiket": "TİRAN", "kavis": 0.25}],
   "bas": 0.0}
  ulke kodlari (ISO sayisal): 792 TR, 008 AL, 756 CH, 076 BR, 858 UY, 300 GR, 100 BG, 380 IT, 250 FR, 276 DE, 840 US ...
  {"n": "zaman", "x": 960, "y": 560, "gen": 1500, "olaylar": [{"t": "20 NİSAN", "m": "İŞLEMLER DONDU", "bas": 0.3}]}
"""
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw

import efektler as E
import cizim_lib as L
from cizim_lib import (nesne, ALTIN, KALTIN, KIRMIZI, BEYAZ, KREM, GRI, KGRI, KOYU, MAVI, YESIL, TURUNCU, yumusak, sinir,
                       cikis, EK_ELEMAN, _r)

# ================================================================ HARITA

_HV = None
DENIZ = (196, 222, 240)
KARA = (244, 238, 222)
SINIR_RENK = (150, 142, 124)
CERCEVE_RENK = (255, 255, 255)


def _veri():
    global _HV
    if _HV is None:
        yol = os.path.join(os.path.dirname(os.path.abspath(__file__)), "harita_veri.json")
        try:
            with open(yol, encoding="utf-8") as f:
                raw = json.load(f)
        except Exception:
            raw = {"kaba": {}, "ince": {}}
        tum = dict(raw.get("kaba", {}))
        tum.update(raw.get("ince", {}))
        _HV = {}
        for k, v in tum.items():
            halkalar = []
            for poly in v["p"]:
                if poly and len(poly[0]) >= 3:
                    a = np.array(poly[0], dtype=float)
                    halkalar.append((a, a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max()))
            if halkalar:
                _HV[k] = halkalar
    return _HV


def _lerp(a, b, u):
    return tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3))


def _bolge_anlik(e, tl):
    b1 = e["bolge"]
    b2 = e.get("bolge2")
    if not b2:
        return b1
    u = yumusak(tl / float(e.get("gecis", 4.0)))
    return [b1[i] + (b2[i] - b1[i]) * u for i in range(4)]


def _kurucu(bolge, kw, kh):
    lon0, lat0, lon1, lat1 = bolge
    cphi = math.cos(math.radians((lat0 + lat1) / 2))
    sc = min(kw / ((lon1 - lon0) * cphi), kh / (lat1 - lat0))
    ox = (kw - (lon1 - lon0) * cphi * sc) / 2
    oy = (kh - (lat1 - lat0) * sc) / 2

    def f(lon, lat):
        return ox + (np.asarray(lon) - lon0) * cphi * sc, oy + (lat1 - np.asarray(lat)) * sc
    return f


def _yazi_pill(d, xy, metin, boyut, k, renk=(20, 30, 50), yazi=(255, 255, 255)):
    font = E.anton(max(10, int(boyut * k)))
    bb = d.textbbox(xy, metin, font=font, anchor="mm")
    pad = boyut * k * 0.28
    d.rounded_rectangle([bb[0] - pad, bb[1] - pad * 0.7, bb[2] + pad, bb[3] + pad * 0.7], radius=pad, fill=renk + (255,))
    d.text(xy, metin, font=font, fill=yazi + (255,), anchor="mm")


def _harita_ciz(s, e, tl, alfa):
    k = s.k * s.z
    x, y, w, h = [float(v) for v in e["kutu"]]
    px0, py0 = s.P(x, y)
    px1, py1 = s.P(x + w, y + h)
    bw, bh = max(8, int(px1 - px0)), max(8, int(py1 - py0))
    giris = yumusak(tl / 0.45)
    if giris <= 0.01:
        return
    veri = _veri()
    bolge = _bolge_anlik(e, tl)
    f = _kurucu(bolge, bw, bh)
    lay = Image.new("RGBA", (bw, bh), DENIZ + (255,))
    d = ImageDraw.Draw(lay)
    # enlem/boylam izgarasi (hafif)
    lon0, lat0, lon1, lat1 = bolge
    adim = 10 if (lon1 - lon0) > 40 else 5
    gcol = _lerp(DENIZ, (255, 255, 255), 0.35)
    for lo in range(int(math.floor(lon0 / adim) * adim), int(lon1) + adim, adim):
        ax, ay = f(lo, lat0)
        bx, by = f(lo, lat1)
        d.line([(float(ax), float(ay)), (float(bx), float(by))], fill=gcol, width=max(1, int(k * 0.8)))
    for la in range(int(math.floor(lat0 / adim) * adim), int(lat1) + adim, adim):
        ax, ay = f(lon0, la)
        bx, by = f(lon1, la)
        d.line([(float(ax), float(ay)), (float(bx), float(by))], fill=gcol, width=max(1, int(k * 0.8)))
    vurgu = {v["ulke"]: v for v in e.get("vurgu", [])}
    pad = (lon1 - lon0) * 0.3
    padb = (lat1 - lat0) * 0.3
    sirali = sorted(veri.items(), key=lambda kv: kv[0] in vurgu)
    for kod, halkalar in sirali:
        v = vurgu.get(kod)
        dolgu = KARA
        kalin = max(1, int(k * 1.2))
        if v:
            u = yumusak((tl - float(v.get("bas", 0))) / 0.6)
            dolgu = _lerp(KARA, tuple(v["renk"]), u)
            kalin = max(2, int(k * (1.2 + 2.0 * u)))
        for (a, mn_x, mx_x, mn_y, mx_y) in halkalar:
            if mx_x < lon0 - pad or mn_x > lon1 + pad or mx_y < lat0 - padb or mn_y > lat1 + padb:
                continue
            xs, ys = f(a[:, 0], a[:, 1])
            pts = list(zip(xs.tolist(), ys.tolist()))
            d.polygon(pts, fill=dolgu)
            d.line(pts + [pts[0]], fill=(110, 100, 84) if v else SINIR_RENK, width=kalin)
    # ulke etiketleri
    for kod, v in vurgu.items():
        if v.get("etiket") and tl > float(v.get("bas", 0)) + 0.3:
            ex, ey = f(v["yer"][0], v["yer"][1]) if v.get("yer") else (bw / 2, bh / 2)
            _yazi_pill(d, (float(ex), float(ey)), v["etiket"], float(v.get("boyut", 30)), k, renk=(24, 34, 54))
    # rotalar
    for r in e.get("rotalar", []):
        t0 = tl - float(r.get("bas", 0))
        if t0 < 0:
            continue
        renk = tuple(r.get("renk") or KIRMIZI)
        ax, ay = [float(v) for v in f(r["a"][0], r["a"][1])]
        bx, by = [float(v) for v in f(r["b"][0], r["b"][1])]
        mx, my = (ax + bx) / 2, (ay + by) / 2
        dx, dy = bx - ax, by - ay
        mesafe = math.hypot(dx, dy) or 1.0
        kav = float(r.get("kavis", 0.25))
        cx_, cy_ = mx - dy / mesafe * mesafe * kav, my + dx / mesafe * mesafe * kav
        if cy_ > my and kav > 0 and abs(dx) > abs(dy):
            cx_, cy_ = mx + dy / mesafe * mesafe * kav, my - dx / mesafe * mesafe * kav
        u = cikis(sinir(t0 / float(r.get("sure", 1.8))))
        n = 70
        pts = []
        for i in range(int(n * u) + 1):
            tt = i / n
            qx = (1 - tt) ** 2 * ax + 2 * (1 - tt) * tt * cx_ + tt ** 2 * bx
            qy = (1 - tt) ** 2 * ay + 2 * (1 - tt) * tt * cy_ + tt ** 2 * by
            pts.append((qx, qy))
        # baslangic noktasi
        rr = 11 * k
        d.ellipse([ax - rr, ay - rr, ax + rr, ay + rr], fill=(24, 34, 54))
        d.ellipse([ax - rr * 0.6, ay - rr * 0.6, ax + rr * 0.6, ay + rr * 0.6], fill=ALTIN)
        if u >= 0.999:
            # varis halkasi (buyuyen)
            fz = ((t0 - float(r.get("sure", 1.8))) * 1.2) % 1.0
            rad = (10 + 38 * fz) * k
            d.ellipse([bx - rad, by - rad, bx + rad, by + rad], outline=_lerp(renk, DENIZ, fz), width=max(2, int(5 * k * (1 - fz) + 1)))
            d.ellipse([bx - 9 * k, by - 9 * k, bx + 9 * k, by + 9 * k], fill=renk, outline=(255, 255, 255), width=int(3 * k))
            if r.get("etiket"):
                _yazi_pill(d, (bx, by - 58 * k * 0.8 - 10 * k), r["etiket"], float(r.get("boyut", 34)), k, renk=(24, 34, 54))
        if len(pts) >= 2:
            kal = 9 * k
            d.line(pts, fill=(24, 34, 54), width=int(kal + 6 * k), joint="curve")
            d.line(pts, fill=renk, width=int(kal), joint="curve")
            hx, hy = pts[-1]
            if u >= 0.999:
                px_, py_ = pts[-2]
                ang = math.atan2(hy - py_, hx - px_)
                hh = 26 * k
                tip = (hx + math.cos(ang) * hh * 0.5, hy + math.sin(ang) * hh * 0.5)
                l_ = (hx + math.cos(ang + 2.5) * hh, hy + math.sin(ang + 2.5) * hh)
                r_ = (hx + math.cos(ang - 2.5) * hh, hy + math.sin(ang - 2.5) * hh)
                d.polygon([tip, l_, r_], fill=(24, 34, 54))
                ic = 0.62
                d.polygon([(hx + (p[0] - hx) * ic, hy + (p[1] - hy) * ic) for p in (tip, l_, r_)], fill=renk)
            else:
                hr = 15 * k
                d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=(255, 255, 255), outline=renk, width=int(4 * k))
    # yuvarlak kose maskesi + saydamlik
    mask = Image.new("L", (bw, bh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, bw - 1, bh - 1], radius=int(26 * k), fill=int(255 * giris * alfa))
    lay.putalpha(mask)
    ox, oy = int(px0), int(py0)
    s.im.alpha_composite(lay, (ox, oy)) if (0 <= ox and 0 <= oy and ox + bw <= s.im.width and oy + bh <= s.im.height) else _guvenli_yapistir(s.im, lay, ox, oy)
    ImageDraw.Draw(s.im).rounded_rectangle([ox, oy, ox + bw - 1, oy + bh - 1], radius=int(26 * k), outline=CERCEVE_RENK + (int(255 * giris * alfa),), width=max(2, int(6 * k)))


def _guvenli_yapistir(im, lay, ox, oy):
    tmp = Image.new("RGBA", im.size, (0, 0, 0, 0))
    tmp.paste(lay, (ox, oy))
    im.alpha_composite(tmp)


EK_ELEMAN["harita"] = _harita_ciz


# ================================================================ ZAMAN CIZGISI

def _zaman_ciz(s, e, tl, alfa):
    k = s.k * s.z
    x, y, gen = float(e.get("x", 960)), float(e.get("y", 560)), float(e.get("gen", 1500))
    olaylar = e.get("olaylar", [])
    n = len(olaylar)
    if not n:
        return
    xs = [x - gen / 2 + gen * (i / (n - 1) if n > 1 else 0.5) for i in range(n)]
    son_bas = max(float(o.get("bas", 0)) for o in olaylar)
    ilerle = sinir(tl / max(0.5, son_bas + 0.4))
    a, b = s.P(x - gen / 2, y), s.P(x - gen / 2 + gen * ilerle, y)
    kal = int(10 * k)
    s.d.line([s.P(x - gen / 2, y), s.P(x + gen / 2, y)], fill=(255, 255, 255, int(70 * alfa)), width=kal)
    s.d.line([a, b], fill=_r(ALTIN, int(255 * alfa)), width=kal)
    for xx, o in zip(xs, olaylar):
        t0 = tl - float(o.get("bas", 0))
        if t0 < 0:
            continue
        u = yumusak(t0 / 0.4)
        renk = tuple(o.get("renk") or ALTIN)
        cx, cy = s.P(xx, y)
        r = 20 * k * u
        s.d.ellipse([cx - r - 5 * k, cy - r - 5 * k, cx + r + 5 * k, cy + r + 5 * k], fill=(20, 30, 50, int(255 * alfa)))
        s.d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=_r(renk, int(255 * alfa)))
        ft = E.anton(max(10, int(float(o.get("tb", 54)) * k)))
        fm = E.kalin(max(10, int(float(o.get("mb", 36)) * k)))
        yaz_a = int(255 * alfa * u)
        s.d.text((cx, cy - 62 * k), o.get("t", ""), font=ft, fill=_r(renk, yaz_a), anchor="mm",
                 stroke_width=max(1, int(4 * k)), stroke_fill=(3, 7, 18, yaz_a))
        for j, satir in enumerate(str(o.get("m", "")).split("|")):
            s.d.text((cx, cy + (62 + 44 * j) * k), satir, font=fm, fill=(244, 241, 232, yaz_a), anchor="mm",
                     stroke_width=max(1, int(4 * k)), stroke_fill=(3, 7, 18, yaz_a))


EK_ELEMAN["zaman"] = _zaman_ciz


# ================================================================ YENI NESNELER (yerel +-210)

def _dondur(pts, ang, cx=0, cy=0):
    c_, s_ = math.cos(ang), math.sin(ang)
    return [(cx + (x - cx) * c_ - (y - cy) * s_, cy + (x - cx) * s_ + (y - cy) * c_) for x, y in pts]


@nesne("ekran_kapali")
def n_ekran_kapali(c, t, p):
    c.elips(0, 150, 130, 10, (0, 0, 0, 60))
    c.rect(-150, -118, 150, 124, (246, 247, 250), 16)
    c.rect(-150, -118, 150, -80, (212, 217, 228), 16)
    c.rect(-150, -96, 150, -80, (212, 217, 228))
    for i, col in enumerate(((236, 96, 86), (240, 190, 70), (96, 200, 110))):
        c.elips(-128 + i * 22, -99, 7, 7, col)
    c.rect(-60, -108, 134, -90, (255, 255, 255), 9)
    c.poly([(0, -62), (-48, 22), (48, 22)], KIRMIZI)
    c.yazi(0, 2, "!", 56, BEYAZ, anton=True)
    satirlar = str(p.get("metin", "GEÇİCİ OLARAK|KAPATILDI")).split("|")
    for j, st in enumerate(satirlar):
        c.yazi(0, 58 + 32 * j, st, 26, (40, 44, 58), anton=True)


@nesne("telefon_hata")
def n_telefon_hata(c, t, p):
    c.elips(0, 150, 80, 9, (0, 0, 0, 60))
    c.rect(-72, -140, 72, 140, (32, 36, 46), 22)
    c.rect(-62, -120, 62, 118, (246, 248, 252), 10)
    c.rect(-22, -134, 22, -128, (70, 76, 90), 3)
    c.elips(0, -40, 36, 36, KIRMIZI)
    c.cizgi([(-16, -56), (16, -24)], 9, BEYAZ)
    c.cizgi([(16, -56), (-16, -24)], 9, BEYAZ)
    for j, st in enumerate(str(p.get("metin", "GİRİŞ|YAPILAMIYOR")).split("|")):
        c.yazi(0, 22 + 26 * j, st, 19, (40, 44, 58), anton=True)
    c.rect(-44, 84, 44, 104, (214, 220, 232), 8)


@nesne("kirmizi_bulten")
def n_kirmizi_bulten(c, t, p):
    c.elips(0, 160, 110, 10, (0, 0, 0, 60))
    c.rect(-112, -156, 112, 156, (248, 244, 232), 8)
    c.rect(-112, -156, 112, -104, KIRMIZI, 8)
    c.rect(-112, -126, 112, -104, KIRMIZI)
    c.yazi(0, -130, str(p.get("metin", "KIRMIZI BÜLTEN")), 25, BEYAZ, anton=True)
    c.elips(0, -38, 38, 40, (118, 126, 140))
    c.elips(0, 52, 72, 56, (118, 126, 140))
    c.rect(-72, 52, 72, 110, (248, 244, 232))
    c.yazi(0, -34, "?", 54, BEYAZ, anton=True)
    c.rect(-80, 118, 80, 126, KGRI, 3)
    c.rect(-60, 132, 60, 140, KGRI, 3)
    c.cerceve(-112, -156, 112, 156, 4, (200, 190, 170), 8)


@nesne("gazete")
def n_gazete(c, t, p):
    c.elips(0, 150, 140, 10, (0, 0, 0, 60))
    c.rect(-160, -124, 160, 128, (236, 230, 214), 8)
    c.yazi(0, -100, str(p.get("ust", "GAZETE")), 28, KOYU, anton=True)
    c.rect(-144, -80, 144, -76, KOYU)
    for j, st in enumerate(str(p.get("metin", "SON DAKİKA|KAÇTI")).split("|")):
        c.yazi(0, -50 + 34 * j, st, 31, KIRMIZI if j == 0 else KOYU, anton=True)
    c.rect(-144, 22, -26, 100, (150, 156, 168), 4)
    for j in range(6):
        c.rect(-10, 24 + j * 14, 144 if j % 3 else 120, 32 + j * 14, (120, 114, 100), 2)
    c.rect(-144, 108, 144, 114, (150, 144, 128), 2)


@nesne("ucak")
def n_ucak(c, t, p):
    govde = (250, 250, 252)
    gol = (150, 160, 178)
    c.poly([(-20, -4), (-62, -118), (-34, -118), (46, -4)], govde)
    c.poly([(-20, 4), (-62, 118), (-34, 118), (46, 4)], govde)
    c.poly([(-120, -4), (-148, -50), (-126, -50), (-86, -4)], govde)
    c.poly([(-120, 4), (-148, 50), (-126, 50), (-86, 4)], govde)
    c.elips(0, 0, 138, 24, govde)
    c.elips(104, 0, 40, 18, govde)
    for i in range(7):
        c.elips(-60 + i * 22, -4, 5, 5, (110, 150, 200))
    c.halka(0, 0, 138, 2, gol) if False else None
    c.cizgi([(-130, 0), (132, 0)], 2, gol)


@nesne("valiz")
def n_valiz(c, t, p):
    c.elips(0, 100, 110, 9, (0, 0, 0, 60))
    c.cizgi([(-36, -62), (-36, -96), (36, -96), (36, -62)], 11, (96, 64, 38))
    c.rect(-108, -62, 108, 96, (160, 108, 62), 16)
    c.rect(-80, -62, -64, 96, (118, 78, 44))
    c.rect(64, -62, 80, 96, (118, 78, 44))
    c.rect(-108, -6, 108, 4, (118, 78, 44))
    c.rect(-16, -14, 16, 12, ALTIN, 3)
    c.yazi(0, 46, str(p.get("metin", "$")), 50, ALTIN, anton=True)


@nesne("terazi")
def n_terazi(c, t, p):
    c.rect(-5, -128, 5, 112, KALTIN, 2)
    c.rect(-64, 112, 64, 130, KALTIN, 6)
    c.rect(-136, -126, 136, -114, ALTIN, 5)
    c.elips(0, -130, 14, 14, ALTIN)
    for sx in (-1, 1):
        ux = sx * 128
        c.cizgi([(ux, -118), (ux - 30, -26)], 4, KALTIN)
        c.cizgi([(ux, -118), (ux + 30, -26)], 4, KALTIN)
        c.dilim(ux, -34, 42, 0, 180, ALTIN)
        c.rect(ux - 42, -37, ux + 42, -31, KALTIN, 2)


@nesne("tokmak")
def n_tokmak(c, t, p):
    c.elips(0, 130, 120, 12, (0, 0, 0, 60))
    c.rect(-120, 96, 120, 130, (110, 74, 46), 10)
    ang = math.radians(-40)
    sap = _dondur([(-16, -8), (150, -8), (150, 8), (-16, 8)], ang)
    c.poly(sap, (150, 104, 60))
    bas = _dondur([(-70, -46), (30, -46), (30, 46), (-70, 46)], ang, 0, 0)
    c.poly(bas, (96, 64, 38))
    ust = _dondur([(-70, -46), (-58, -46), (-58, 46), (-70, 46)], ang)
    c.poly(ust, KALTIN)


@nesne("bos_kasa")
def n_bos_kasa(c, t, p):
    c.elips(0, 150, 120, 10, (0, 0, 0, 60))
    c.rect(-110, -116, 120, 120, KGRI, 14)
    c.rect(-86, -92, 96, 96, (22, 26, 32), 8)
    c.poly([(-110, -116), (-168, -90), (-168, 96), (-110, 120)], (112, 122, 136))
    c.elips(-139, 0, 20, 20, (86, 96, 108))
    c.halka(-139, 0, 20, 3, (190, 198, 210))
    c.yazi(5, 0, str(p.get("metin", "0")), 96, KIRMIZI, anton=True)


@nesne("kullanici_kalabalik")
def n_kullanici_kalabalik(c, t, p):
    rnd = __import__("random").Random(4)
    for sira in range(3):
        for i in range(5):
            x = -110 + i * 55 + (sira % 2) * 22
            y = -50 + sira * 62
            col = L.GOMLEK[(i + sira) % len(L.GOMLEK)]
            c.elips(x, y - 14, 15, 16, L.TENLER[(i * 2 + sira) % 4])
            c.elips(x, y + 22, 24, 22, col)


# ================================================================ ATM / PARA YAGMURU (dolar videosu)

@nesne("atm")
def n_atm(c, t, p):
    c.elips(0, 140, 96, 10, (0, 0, 0, 70))
    c.rect(-84, -130, 84, 134, (70, 86, 112), 16)
    c.rect(-70, -116, 70, -26, (14, 38, 32), 10)
    c.cerceve(-70, -116, 70, -26, 4, (150, 190, 170), 10)
    c.yazi(0, -76, p.get("sembol", "$"), 56, YESIL, anton=True)
    for r_ in range(3):
        for k in range(3):
            c.rect(-46 + k * 34, -10 + r_ * 20, -24 + k * 34, 6 + r_ * 20, (160, 172, 190), 3)
    c.rect(-50, 62, 50, 76, (24, 30, 40), 4)
    c.rect(-58, 84, 58, 118, (18, 22, 30), 6)
    ph = (t % 2.4) / 2.4
    kay = min(1.0, ph / 0.45) if ph < 0.8 else max(0.0, 1.0 - (ph - 0.8) / 0.2)
    if kay > 0:
        y1 = 112 - 46 * kay
        c.rect(-44, y1 - 24, 44, y1 + 6, (88, 196, 120), 4)
        c.yazi(0, y1 - 9, p.get("sembol", "$"), 26, (220, 250, 228))


@nesne("para_yagmuru")
def n_para_yagmuru(c, t, p):
    for i in range(9):
        per = 1.7 + (i % 3) * 0.35
        ph = ((t + i * 0.41) % per) / per
        x = -170 + i * 42 + 10 * math.sin(t * 2 + i)
        y = -150 + ph * 310
        c.rect(x - 22, y - 12, x + 22, y + 12, (88, 196, 120), 4)
        c.yazi(x, y, p.get("sembol", "$"), 20, (220, 250, 228))


# ================================================================ BITCOIN
BTC_TURUNCU = (247, 147, 26)


@nesne("btc", "bitcoin")
def n_btc(c, t, p):
    r = 96
    c.elips(0, 8, r + 6, r + 6, (150, 80, 10))
    c.elips(0, 0, r, r, BTC_TURUNCU)
    c.elips(0, 0, r - 16, r - 16, (255, 176, 66))
    c.yazi(0, 4, "B", 132, (255, 247, 226), anton=True)
    c.rect(-12, -92, -4, -70, (255, 247, 226))
    c.rect(10, -92, 18, -70, (255, 247, 226))
    c.rect(-12, 70, -4, 92, (255, 247, 226))
    c.rect(10, 70, 18, 92, (255, 247, 226))
