"""Gram altin fiyat grafigi (gercek veri: altin_ham.json -> ons * USDTRY / 31,1035). Uzun video sahnesi 'fgraf' icin kare uretir.
spec: {"arka":"sikke_kulce","ciz":[bas,bit],"goster":["zirve",..],"yeni":[["mart",0.8],..]}  (ciz: cizginin 0-1 ilerleme araligi)
"""
import json
import math
import os
import datetime as dt
from PIL import Image, ImageDraw, ImageFilter

import efektler as E

KLASOR = os.path.dirname(os.path.abspath(__file__))
W, H = 1920, 1080
X0, X1, Y0, Y1 = 150, 1540, 300, 800          # cizim alani
YMIN, YMAX = 5450.0, 8000.0
ALTIN = (255, 196, 46)
BEYAZ = (244, 241, 232)
KIRMIZI = (232, 70, 60)
YESIL = (70, 190, 120)
MAVI = (96, 150, 240)
SS = 2

_V = {}
_ST = {}
_KARE = {}


def _ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def veri():
    if "s" in _V:
        return _V["s"]
    d = json.load(open(os.path.join(KLASOR, "altin_ham.json")))
    ons, kur = d["ons"], d["kur"]
    kk = sorted(kur)
    s = []
    j = 0
    son_kur = kur[kk[0]]
    for t in sorted(ons):
        if t < "2025-12-01":
            continue
        while j < len(kk) and kk[j] <= t:
            son_kur = kur[kk[j]]
            j += 1
        s.append((dt.date.fromisoformat(t), ons[t] * son_kur / 31.1035))
    _V["s"] = s
    return s


def _xy(t, v, d0, d1):
    x = X0 + (t - d0).days / max(1, (d1 - d0).days) * (X1 - X0)
    y = Y1 - (v - YMIN) / (YMAX - YMIN) * (Y1 - Y0)
    return x, y


def _noktalar():
    s = veri()
    d0, d1 = s[0][0], s[-1][0]
    return [_xy(t, v, d0, d1) for t, v in s], s, d0, d1


def _arka(ad):
    if ("arka", ad) in _ST:
        return _ST[("arka", ad)]
    base = Image.new("RGB", (W, H), (7, 12, 26))
    if ad:
        p = os.path.join(KLASOR, "ozel", f"altin_{ad}.jpg")
        im = Image.open(p).convert("RGB")
        o = max(W / im.width, H / im.height)
        im = im.resize((int(im.width * o) + 1, int(im.height * o) + 1), Image.LANCZOS)
        im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
        im = im.filter(ImageFilter.GaussianBlur(14))
        base = Image.blend(im, base, 0.80)
    # grafik paneli
    pn = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(pn)
    d.rounded_rectangle([X0 - 60, Y0 - 170, 1890, Y1 + 82], radius=36, fill=(6, 10, 24, 170), outline=(255, 196, 46, 90), width=3)
    base = base.convert("RGBA")
    base.alpha_composite(pn)
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gl)
    for v in range(5500, 8001, 500):
        y = Y1 - (v - YMIN) / (YMAX - YMIN) * (Y1 - Y0)
        gd.line([(X0, y), (X1, y)], fill=(255, 255, 255, 24), width=2)
    base.alpha_composite(gl)
    d = ImageDraw.Draw(base)
    # ay isimleri
    pts, s, d0, d1 = _noktalar()
    aylar = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
    f = E.kalin(34)
    for yil, ay in [(2025, 12)] + [(2026, m) for m in range(1, 13)]:
        t = dt.date(yil, ay, 1)
        if t < d0 or t > d1:
            continue
        x, _ = _xy(t, YMIN, d0, d1)
        d.line([(x, Y1), (x, Y1 + 12)], fill=(255, 255, 255, 120), width=2)
        d.text((x + 6, Y1 + 40), aylar[ay - 1], font=f, fill=(170, 180, 200, 255), anchor="lm")
    d.text((X0 - 20, Y0 - 105), "GRAM ALTIN", font=E.anton(78), fill=ALTIN + (255,), anchor="lm")
    d.text((X0 - 18, Y0 - 45), "günlük kapanış · son bir yıl", font=E.kalin(36), fill=(190, 198, 214, 255), anchor="lm")
    out = base.convert("RGB")
    _ST[("arka", ad)] = out
    return out


def _tara(ci, ad):
    """katman uzerinde SS kat buyuk cizim icin yardimcilar"""
    return ci


def _katman(spec, tl):
    pts, s, d0, d1 = _noktalar()
    n = len(pts)
    a0, a1 = spec.get("ciz", [1.0, 1.0])
    gec = _ease((tl - 0.2) / 2.4)
    ilerle = a0 + (a1 - a0) * gec
    lay = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    k = ilerle * (n - 1)
    ki = int(k)
    gorun = [(x * SS, y * SS) for x, y in pts[:ki + 1]]
    if ki < n - 1:
        fx = k - ki
        x = pts[ki][0] + (pts[ki + 1][0] - pts[ki][0]) * fx
        y = pts[ki][1] + (pts[ki + 1][1] - pts[ki][1]) * fx
        gorun.append((x * SS, y * SS))
    # dolgu
    if len(gorun) > 2:
        poly = gorun + [(gorun[-1][0], Y1 * SS), (gorun[0][0], Y1 * SS)]
        d.polygon(poly, fill=(255, 196, 46, 30))
    if len(gorun) > 1:
        d.line(gorun, fill=(255, 196, 46, 55), width=14 * SS, joint="curve")
        d.line(gorun, fill=ALTIN + (255,), width=6 * SS, joint="curve")
    ucx, ucy = gorun[-1][0] / SS, gorun[-1][1] / SS

    gost = set(spec.get("goster", []))
    yeni = {a: dl for a, dl in spec.get("yeni", [])}
    ogeler = list(gost) + list(yeni)

    def alfa(ad):
        if ad in gost:
            return 1.0
        return _ease((tl - yeni[ad]) / 0.7)

    f = E.anton(44)
    for ad in ogeler:
        a = alfa(ad)
        if a <= 0.01:
            continue
        A = int(255 * a)
        if ad == "zirve":
            i0 = min(range(n), key=lambda q: abs((s[q][0] - dt.date(2026, 1, 27)).days))
            i1 = min(range(n), key=lambda q: abs((s[q][0] - dt.date(2026, 2, 3)).days))
            xs = [pts[q][0] for q in range(i0, i1 + 1)]
            ys = [pts[q][1] for q in range(i0, i1 + 1)]
            x0_, x1_, y0_, y1_ = min(xs) - 34, max(xs) + 34, min(ys) - 34, max(ys) + 34
            d.arc([x0_ * SS, y0_ * SS, x1_ * SS, y1_ * SS], -90, -90 + 360 * a, fill=KIRMIZI + (255,), width=9 * SS)
            d.text(((x0_ + x1_) / 2 * SS - 70 * SS, (y0_ - 36) * SS), "OCAK REKORU", font=E.anton(44 * SS), fill=BEYAZ + (A,), anchor="mm",
                   stroke_width=5 * SS, stroke_fill=(0, 0, 0, A))
        elif ad == "mart":
            i0 = min(range(n), key=lambda q: abs((s[q][0] - dt.date(2026, 3, 2)).days))
            i1 = min(range(n), key=lambda q: abs((s[q][0] - dt.date(2026, 3, 31)).days))
            xs = [pts[q][0] for q in range(i0, i1 + 1)]
            ys = [pts[q][1] for q in range(i0, i1 + 1)]
            x0_, x1_, y0_, y1_ = min(xs) - 26, max(xs) + 26, min(ys) - 26, max(ys) + 26
            d.arc([x0_ * SS, y0_ * SS, x1_ * SS, y1_ * SS], -90, -90 + 360 * a, fill=KIRMIZI + (255,), width=9 * SS)
            d.text(((x0_ + x1_) / 2 * SS, (y0_ - 36) * SS), "MART DÜŞÜŞÜ", font=E.anton(44 * SS), fill=BEYAZ + (A,), anchor="mm",
                   stroke_width=5 * SS, stroke_fill=(0, 0, 0, A))
        elif ad == "bugun":
            cx, cy = pts[-1]
            r = 16 + 10 * (0.5 + 0.5 * math.sin(tl * 5))
            yl = 345
            yy = yl + 36
            while yy < cy - 24:
                d.line([(cx * SS, yy * SS), (cx * SS, min(yy + 12, cy - 24) * SS)], fill=BEYAZ + (A,), width=4 * SS)
                yy += 24
            d.ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS], outline=BEYAZ + (A,), width=5 * SS)
            d.ellipse([(cx - 11) * SS, (cy - 11) * SS, (cx + 11) * SS, (cy + 11) * SS], fill=BEYAZ + (A,))
            d.text((cx * SS, yl * SS), "BUGÜN", font=E.anton(46 * SS), fill=BEYAZ + (A,), anchor="mm",
                   stroke_width=5 * SS, stroke_fill=(0, 0, 0, A))
        elif ad in ("destek", "derin"):
            v = 6000 if ad == "destek" else 5750
            y = Y1 - (v - YMIN) / (YMAX - YMIN) * (Y1 - Y0)
            ren = YESIL if ad == "destek" else (60, 150, 230)
            xe = X0 + (X1 - X0) * a
            x = X0
            while x < xe:
                d.line([(x * SS, y * SS), (min(x + 26, xe) * SS, y * SS)], fill=ren + (255,), width=6 * SS)
                x += 44
            d.text(((X1 + 24) * SS, y * SS), ("6.000 DESTEK" if ad == "destek" else "5.750 DERİN DESTEK"), font=E.anton(34 * SS),
                   fill=ren + (A,), anchor="lm", stroke_width=4 * SS, stroke_fill=(0, 0, 0, A))
        elif ad == "direnc":
            ya = Y1 - (6600 - YMIN) / (YMAX - YMIN) * (Y1 - Y0)
            yb = Y1 - (6350 - YMIN) / (YMAX - YMIN) * (Y1 - Y0)
            d.rectangle([X0 * SS, ya * SS, (X0 + (X1 - X0) * a) * SS, yb * SS], fill=KIRMIZI + (int(70 * a),), outline=KIRMIZI + (A,), width=4 * SS)
            d.text(((X1 + 24) * SS, (ya + yb) / 2 * SS - 18 * SS), "DİRENÇ", font=E.anton(38 * SS), fill=KIRMIZI + (A,), anchor="lm",
                   stroke_width=4 * SS, stroke_fill=(0, 0, 0, A))
            d.text(((X1 + 24) * SS, (ya + yb) / 2 * SS + 22 * SS), "6.350-6.600", font=E.anton(34 * SS), fill=KIRMIZI + (A,), anchor="lm",
                   stroke_width=4 * SS, stroke_fill=(0, 0, 0, A))
    return lay.resize((W, H), Image.LANCZOS)


def kare(spec, tl):
    """spec sahnesi icin tl. saniyedeki kare (RGB 1920x1080)"""
    anah = json.dumps(spec, sort_keys=True, ensure_ascii=False)
    sonu = 3.2 + max([d for _, d in spec.get("yeni", [])] + [0])
    bitti = tl > sonu
    if bitti:
        tl = round(tl * 8) / 8.0 if tl < 60 else 60.0
        anah = anah + "|%.3f" % tl
        if anah in _KARE:
            return _KARE[anah]
    fr = _arka(spec.get("arka")).convert("RGBA")
    fr.alpha_composite(_katman(spec, tl))
    fr = fr.convert("RGB")
    if bitti:
        _KARE[anah] = fr
    return fr


if __name__ == "__main__":
    import sys
    sp = {"arka": "sikke_kulce", "ciz": [0, 1], "goster": ["zirve", "mart", "destek", "derin", "direnc"], "yeni": [["bugun", 0.5]]}
    kare(sp, 4.0).save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/grafik_test.jpg", quality=90)
