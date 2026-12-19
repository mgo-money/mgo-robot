"""Mantar pano: gorseller kucuk igneyle panoya asilmis gibi gorunur (uzun video, 1920x1080).
Bir plan ogesi (shot) icin:
  "pano": [ {"g": "ad", "yuk": 520, "x": 560, "y": 420, "aci": -3, "gecikme": 0.0}, ... ]   (1-3 gorsel; x,y/aci yoksa otomatik yerlesir)
  "not":  [ {"m": "CIPALAMA ETKISI", "x": 960, "y": 120, "aci": -2, "gecikme": 0.6} ]          (yapiskan not kagidi, igneli)
  "tam":  "ad"   -> 9:16 gorsel: ekranin tamami boyunca, tek basina (kenarlar bulanik)
Altyazi alti (y > 780) bos birakilir.
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import efektler as E

W, H = 1920, 1080
KLASOR = os.path.dirname(os.path.abspath(__file__))
KULLANIM_Y = (70, 770)          # panoda gorsellerin duracagi dikey aralik
_BG = None
_KARTLAR = {}


def lerp(a, b, p):
    return float(a + (b - a) * p)


def ease(p):
    p = min(1.0, max(0.0, float(p)))
    return p * p * (3 - 2 * p)


def geri(p):
    p = min(1.0, max(0.0, float(p)))
    c1, c3 = 1.4, 2.4
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2


def _gurultu(rng, w, h, olcek, genlik):
    kucuk = rng.standard_normal((max(2, h // olcek), max(2, w // olcek))).astype("float32")
    im = Image.fromarray(((kucuk - kucuk.min()) / (kucuk.max() - kucuk.min()) * 255).astype("uint8"))
    im = im.resize((w, h), Image.BICUBIC)
    return (np.asarray(im, dtype="float32") / 255.0 - 0.5) * genlik


def pano_arka():
    """Mantar doku + koyu ahsap cerceve (bir kez uretilir)."""
    global _BG
    if _BG is not None:
        return _BG
    rng = np.random.default_rng(7)
    taban = np.zeros((H, W, 3), dtype="float32")
    taban[:] = (181, 134, 88)
    n = _gurultu(rng, W, H, 3, 46) + _gurultu(rng, W, H, 9, 40) + _gurultu(rng, W, H, 40, 30) + _gurultu(rng, W, H, 160, 26)
    taban += n[:, :, None] * np.array([1.0, 0.86, 0.66], dtype="float32")
    # koyu mantar benekleri ve acik tanecikler
    for _ in range(14000):
        x, y = int(rng.integers(0, W)), int(rng.integers(0, H))
        r = int(rng.integers(1, 4))
        k = float(rng.choice([-1, 1])) * float(rng.uniform(18, 58))
        taban[max(0, y - r):y + r, max(0, x - r):x + r] += k * np.array([1.0, 0.84, 0.62], dtype="float32")
    # yumusak isik: ortada acik, kenarlarda koyu
    yy, xx = np.mgrid[0:H, 0:W].astype("float32")
    d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.46) / (H * 0.66)) ** 2)
    taban *= (1.10 - 0.34 * np.clip(d, 0, 1.4) ** 1.6)[:, :, None]
    im = Image.fromarray(np.clip(taban, 0, 255).astype("uint8")).convert("RGBA")
    d2 = ImageDraw.Draw(im)
    # ahsap cerceve
    cw = 46
    kutu = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    kd = ImageDraw.Draw(kutu)
    for i in range(cw):
        t = i / cw
        r, g, b = (int(lerp(94, 52, t)), int(lerp(62, 33, t)), int(lerp(36, 18, t)))
        kd.rectangle([i, i, W - 1 - i, H - 1 - i], outline=(r, g, b, 255))
    # ahsap damari
    for _ in range(90):
        x = int(rng.integers(0, W))
        kd.line([(x, 0), (x + int(rng.integers(-8, 8)), cw)], fill=(40, 25, 14, 90), width=1)
        kd.line([(x, H - cw), (x + int(rng.integers(-8, 8)), H)], fill=(40, 25, 14, 90), width=1)
    for _ in range(50):
        y = int(rng.integers(0, H))
        kd.line([(0, y), (cw, y + int(rng.integers(-8, 8)))], fill=(40, 25, 14, 90), width=1)
        kd.line([(W - cw, y), (W, y + int(rng.integers(-8, 8)))], fill=(40, 25, 14, 90), width=1)
    # cerceve ici golge
    golge = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(golge)
    gd.rectangle([cw - 4, cw - 4, W - cw + 4, H - cw + 4], outline=(0, 0, 0, 170), width=14)
    golge = golge.filter(ImageFilter.GaussianBlur(10))
    im.alpha_composite(golge)
    im.alpha_composite(kutu)
    _BG = im.convert("RGB")
    return _BG


def _yol(plan, ad):
    return os.path.join(KLASOR, "ozel", f"{plan.get('foto_on', '')}{ad}.jpg")


def _kart(plan, ad, yuk):
    """Beyaz kenarlikli fotograf karti: RGBA (kose golgesiz)."""
    anah = (plan.get("foto_on", ""), ad, int(yuk))
    if anah in _KARTLAR:
        return _KARTLAR[anah]
    im = Image.open(_yol(plan, ad)).convert("RGB")
    h = int(yuk)
    w = max(160, int(im.width * h / im.height))
    oran = h / im.height
    im = im.resize((w, h), Image.LANCZOS)
    if oran > 1.15:
        im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2))
    b = max(12, h // 38)
    alt = b * 2 + 6
    kart = Image.new("RGBA", (w + 2 * b, h + b + alt), (247, 244, 235, 255))
    kart.paste(im, (b, b))
    # ince kenar cizgisi
    ImageDraw.Draw(kart).rectangle([0, 0, kart.width - 1, kart.height - 1], outline=(214, 208, 192, 255), width=2)
    _KARTLAR[anah] = kart
    return kart


def _not_kagidi(metin, boyut=44):
    """Sari yapiskan not (kisa baslik / kavram adi)."""
    anah = ("not", metin, boyut)
    if anah in _KARTLAR:
        return _KARTLAR[anah]
    f = E.anton(boyut)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    satirlar = metin.split("\n")
    gw = max(int(tmp.textlength(s, font=f)) for s in satirlar)
    w, h = gw + 90, len(satirlar) * int(boyut * 1.25) + 84
    k = Image.new("RGBA", (w, h), (255, 226, 102, 255))
    d = ImageDraw.Draw(k)
    for i in range(h):          # hafif gradyan
        a = int(26 * i / h)
        d.line([(0, i), (w, i)], fill=(255 - a, 226 - a, 102 - a // 2, 255))
    y = 44 + int(boyut * 0.6)
    for s in satirlar:
        d.text((w // 2, y), s, font=f, fill=(58, 38, 14, 255), anchor="mm")
        y += int(boyut * 1.25)
    d.polygon([(w - 38, h), (w, h - 38), (w, h)], fill=(214, 186, 70, 255))
    _KARTLAR[anah] = k
    return k


def _igne(kat, cx, cy, olcek=1.0):
    """Kirmizi plastik igne basi: golge + govde + isik yansimasi."""
    r = int(15 * olcek)
    gol = Image.new("RGBA", (r * 5, r * 5), (0, 0, 0, 0))
    ImageDraw.Draw(gol).ellipse([r * 1.6, r * 2.1, r * 3.6, r * 4.0], fill=(0, 0, 0, 120))
    gol = gol.filter(ImageFilter.GaussianBlur(r * 0.35))
    kat.alpha_composite(gol, (int(cx - r * 2.5 + r * 0.55), int(cy - r * 2.5 + r * 0.8)))
    ig = Image.new("RGBA", (r * 5, r * 5), (0, 0, 0, 0))
    d = ImageDraw.Draw(ig)
    m = r * 2.5
    d.ellipse([m - r, m - r, m + r, m + r], fill=(196, 28, 34, 255), outline=(120, 14, 18, 255), width=max(1, r // 6))
    d.ellipse([m - r * 0.55, m - r * 0.62, m + r * 0.5, m + r * 0.45], fill=(226, 62, 62, 255))
    d.ellipse([m - r * 0.52, m - r * 0.68, m - r * 0.05, m - r * 0.22], fill=(255, 205, 200, 235))
    kat.alpha_composite(ig, (int(cx - m), int(cy - m)))


def _yapistir(zemin, kart, cx, cy, aci, p, igne_olcek=1.0, yuksel=0.0):
    cx, cy, aci, p = float(cx), float(cy), float(aci), float(p)
    """Karti (cx,cy) merkezli, aci derece donuk koy; golge + igne. p: 0..1 giris ilerlemesi."""
    z = lerp(1.16, 1.0, ease(p))
    a = min(1.0, p * 1.8)
    kw, kh = max(8, int(kart.width * z)), max(8, int(kart.height * z))
    k2 = kart.resize((kw, kh), Image.BICUBIC) if z != 1.0 else kart
    if aci:
        k2 = k2.rotate(aci, expand=True, resample=Image.BICUBIC)
    gol = Image.new("RGBA", k2.size, (0, 0, 0, 0))
    gol.putalpha(k2.getchannel("A").point(lambda v: int(v * 0.55)))
    gol = gol.filter(ImageFilter.GaussianBlur(11 + 12 * (1 - ease(p))))
    off = 9 + 34 * (1 - ease(p))
    if a < 1.0:
        k2 = k2.copy()
        k2.putalpha(k2.getchannel("A").point(lambda v: int(v * a)))
    zr = zemin
    zr.alpha_composite(gol, (int(cx - gol.width / 2 + off * 0.5), int(cy - gol.height / 2 + off)))
    zr.alpha_composite(k2, (int(cx - k2.width / 2), int(cy - k2.height / 2)))
    # igne: kartin ust ortasina (donuse gore)
    if p > 0.78:
        ip = geri((p - 0.78) / 0.22)
        rad = math.radians(aci)
        tx, ty = 0, -kart.height / 2 * z + 20
        ix = cx + ty * math.sin(rad)
        iy = cy + ty * math.cos(rad)
        _igne(zr, ix, iy - (1 - ip) * 26, igne_olcek * (0.6 + 0.4 * ip))


def otomatik_yerlesim(n, orta=False):
    """n gorsel icin (x, y, yuk, aci) listesi. orta=True: yanlar cizimlere ayrilir (n<=2)."""
    ust, alt = KULLANIM_Y
    oy = (ust + alt) // 2
    if orta:
        if n == 1:
            return [(960, oy, 470, -1.2)]
        if n == 2:
            return [(800, 228, 290, -2.0), (1120, 598, 290, 1.6)]
    if n == 1:
        return [(W // 2, oy, 620, -1.0)]
    if n == 2:
        return [(470, oy + 6, 490, -1.8), (1440, oy - 8, 490, 1.5)]
    return [(465, 212, 296, -2.0), (1470, 216, 296, 1.6), (950, 596, 296, -0.8)]


def cakisma(kutular_listesi, pay=6):
    """Kutu listesinde ust uste binen cift var mi? [(i,j)] dondurur."""
    bos = []
    for i in range(len(kutular_listesi)):
        for j in range(i + 1, len(kutular_listesi)):
            a, b = kutular_listesi[i], kutular_listesi[j]
            if a[0] < b[2] - pay and b[0] < a[2] - pay and a[1] < b[3] - pay and b[1] < a[3] - pay:
                bos.append((i, j))
    return bos


def _boyut(plan, ad, yuk, aci):
    try:
        k = _kart(plan, ad, 200)
        w = k.width * yuk / 200.0
        h = k.height * yuk / 200.0
    except Exception:
        w, h = yuk * 1.6, yuk
    rad = math.radians(abs(aci))
    return w * math.cos(rad) + h * math.sin(rad), h * math.cos(rad) + w * math.sin(rad)


def kutular(sh, plan=None, n=None):
    """n gorsellik yerlesimin kutulari (x0,y0,x1,y1); cizimlerle cakisma kontrolu icin."""
    pano = sh.get("pano") or []
    n = len(pano) if n is None else n
    orta = bool((sh.get("cizim") or {}).get("ogeler")) and len(pano) <= 2
    yer = otomatik_yerlesim(n, orta) if n else []
    cikti = []
    for i in range(n):
        x, y, yuk, aci = yer[i]
        bw, bh = _boyut(plan, pano[i]["g"], yuk, aci) if plan else (yuk * 1.7, yuk * 1.2)
        cikti.append((x - bw / 2, y - bh / 2, x + bw / 2, y + bh / 2))
    for nt in sh.get("not") or []:
        kk = _not_kagidi(nt["m"], nt.get("bo", 44))
        cikti.append((nt["x"] - kk.width / 2, nt["y"] - kk.height / 2, nt["x"] + kk.width / 2, nt["y"] + kk.height / 2))
    return cikti


def kontrol(sh, plan):
    """Her gecis asamasinda (1..n gorsel) cakisma var mi: hata listesi."""
    hata = []
    for n in range(1, len(sh.get("pano") or []) + 1):
        c = cakisma(kutular(sh, plan, n))
        if c:
            hata.append((n, c))
    return hata


def pano_kare(sh, t, p, plan, arka=None):
    """1920x1080 RGB: pano + iginelenmis gorseller. t: shot basindan gecen sure, p: 0..1 shot ilerlemesi.
    Gorsel sayisi arttikca onceki gorseller yeni yerlesime kayar ve kuculur."""
    t = float(t); p = float(p)
    zemin = (arka or pano_arka()).convert("RGBA")
    pano = sh.get("pano") or []
    orta = bool((sh.get("cizim") or {}).get("ogeler")) and len(pano) <= 2
    zam = []
    for i, g in enumerate(pano):
        z = float(g.get("t", 0.35 + 0.9 * i))
        if zam:
            z = max(z, zam[-1] + 0.4)      # gorseller her zaman sirayla gelir
        zam.append(z)
    GEC = 0.7
    n_simdi = sum(1 for z in zam if t >= z)
    n_simdi = min(n_simdi, len(pano))
    for i, g in enumerate(pano):
        if t < zam[i]:
            continue
        gp = (t - zam[i]) / 0.55
        # konum/boyut: yerlesim n_simdi; son gelen gorsel sonrasi gecis suresince eskisinden kayar
        yeni = otomatik_yerlesim(n_simdi, orta)[i]
        gecis = 1.0
        if n_simdi > 1 and i < n_simdi - 1:
            gecis = ease((t - zam[n_simdi - 1]) / GEC)
            eski = otomatik_yerlesim(n_simdi - 1, orta)[i]
            x = lerp(eski[0], yeni[0], gecis); y = lerp(eski[1], yeni[1], gecis)
            yuk = lerp(eski[2], yeni[2], gecis); aci = lerp(eski[3], yeni[3], gecis)
        else:
            x, y, yuk, aci = yeni
        baz = max(otomatik_yerlesim(m, orta)[i][2] for m in range(i + 1, len(pano) + 1))
        kart = _kart(plan, g["g"], baz)
        sk = yuk / baz
        if abs(sk - 1) > 0.004:
            kart = kart.resize((max(8, int(kart.width * sk)), max(8, int(kart.height * sk))), Image.BICUBIC)
        sal = 0.35 * math.sin(t * 1.1 + i * 1.7) if gp >= 1.0 else 0.0
        _yapistir(zemin, kart, x, y + 2.0 * math.sin(t * 0.8 + i), aci + sal, gp)
    for j, nt in enumerate(sh.get("not") or []):
        gp = (t - float(nt.get("t", 0.5 + 0.5 * j))) / 0.5
        if gp <= 0:
            continue
        kk = _not_kagidi(nt["m"], nt.get("bo", 44))
        _yapistir(zemin, kk, nt["x"], nt["y"], nt.get("aci", -2.0), gp, igne_olcek=0.8)
    z = 1.0 + 0.025 * ease(p)
    im = zemin.convert("RGB")
    if z > 1.0005:
        ww, hh = W / z, H / z
        x0, y0 = (W - ww) / 2, (H - hh) / 2
        im = im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + ww, y0 + hh))
    return im


_TAM = {}


def tam_kare(ad, p, plan):
    p = float(p)
    """9:16 gorsel: boydan boya, tek basina; yanlar ayni gorselin bulanik/karartilmis hali."""
    anah = (plan.get("foto_on", ""), ad)
    if anah not in _TAM:
        im = Image.open(_yol(plan, ad)).convert("RGB")
        o = max(W / im.width, H / im.height)
        bg = im.resize((int(im.width * o) + 2, int(im.height * o) + 2), Image.BILINEAR)
        bx, by = (bg.width - W) // 2, (bg.height - H) // 2
        bg = bg.crop((bx, by, bx + W, by + H)).filter(ImageFilter.GaussianBlur(38))
        bg = Image.blend(bg, Image.new("RGB", (W, H), (0, 0, 0)), 0.45)
        w = int(im.width * H / im.height)
        on = im.resize((w, H), Image.LANCZOS)
        _TAM[anah] = (bg, on)
    bg, on = _TAM[anah]
    z = 1.0 + 0.04 * ease(p)
    fr = bg.copy()
    if z > 1.0005:
        w2, h2 = int(on.width * z), int(on.height * z)
        on2 = on.resize((w2, h2), Image.BILINEAR)
        fr.paste(on2, ((W - w2) // 2, (H - h2) // 2))
    else:
        fr.paste(on, ((W - on.width) // 2, 0))
    return fr


_YAT = {}


def yat_kare(ad, p, plan, hareket="zi"):
    """Tam ekran fotograf. 16:9'a yakinsa ekrani doldurur; degilse oraniyla ortada durur, arkasi ayni gorselin bulanik hali.
    Yavas yakinlasma (zi) ya da uzaklasma (zo)."""
    p = float(p)
    anah = (plan.get("foto_on", ""), ad)
    if anah not in _YAT:
        im = Image.open(_yol(plan, ad)).convert("RGB")
        oran = im.width / im.height
        if abs(oran - W / H) < 0.16:
            o = max(W / im.width, H / im.height)
            kapla = im.resize((int(math.ceil(im.width * o)) + 2, int(math.ceil(im.height * o)) + 2), Image.LANCZOS)
            _YAT[anah] = ("kapla", kapla, None, None)
        else:
            o = max(W / im.width, H / im.height)
            bg = im.resize((int(im.width * o) + 2, int(im.height * o) + 2), Image.BILINEAR)
            bx, by = (bg.width - W) // 2, (bg.height - H) // 2
            bg = bg.crop((bx, by, bx + W, by + H)).filter(ImageFilter.GaussianBlur(40))
            bg = Image.blend(bg, Image.new("RGB", (W, H), (0, 0, 0)), 0.5)
            s = min(W * 0.90 / im.width, H * 0.86 / im.height)
            on = im.resize((max(2, int(im.width * s)), max(2, int(im.height * s))), Image.LANCZOS)
            if s > 1.15:
                on = on.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
            gol = Image.new("L", (on.width + 120, on.height + 120), 0)
            gol.paste(255, (60, 60, 60 + on.width, 60 + on.height))
            gol = gol.filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * 0.65))
            _YAT[anah] = ("kutu", bg, on, gol)
    tur, a, b, c = _YAT[anah]
    e = ease(p)
    z = (1.0 + 0.07 * e) if hareket == "zi" else (1.07 - 0.07 * e)
    if tur == "kapla":
        ww, hh = W / z, H / z
        x0, y0 = (a.width - ww) / 2, (a.height - hh) / 2
        return a.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + ww, y0 + hh))
    fr = a.copy()
    zz = 1.0 + (z - 1.0) * 0.6
    w2, h2 = int(b.width * zz), int(b.height * zz)
    on2 = b.resize((w2, h2), Image.BILINEAR)
    gx, gy = (W - w2) // 2, (H - h2) // 2 - 10
    fr.paste((0, 0, 0), (gx - 60, gy - 60 + 14), c.resize((w2 + 120, h2 + 120)))
    fr.paste(on2, (gx, gy))
    return fr
