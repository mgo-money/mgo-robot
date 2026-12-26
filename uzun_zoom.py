"""Uzun video: ZOOM-VURGU ve ARAMA sahneleri (1920x1080).
Plan ogesi (shot) alanlari:
  "zoom": {"g": "turkis",                     # ozel/<foto_on><g>.jpg  (uzun yazi / haber / tablo gorseli)
           "hedefler": [ {"an": "39 bin 508", "ofs": 0.0, "kutu": [x0,y0,x1,y1], "vurgu": "sari"|"cizgi"|"yok", "z": 2.4} ]}
      kutu = gorselin oranlari (0-1). Once gorselin TAMAMI gorunur, anlatici o ifadeyi soyleyince kamera oraya yaklasir,
      isaretleyici (fosforlu) cizilir; sonraki hedefte kamera oradan oraya kayar.
  "arama": {"sorgu": "dolar kaç tl", "sonuc": "dolar", "hedefler": [...]}   # arama cubugu yazma + fare tiklama, sonra sonuc gorseli zoom
Arama cubugu marka logosu icermez (yalniz genel arama kutusu).
"""
import math
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import efektler as E

W, H = 1920, 1080
VH = 800                  # gorunum yuksekligi; altinda altyazi seridi (yazilar gorselin ustune binmesin)
BANT = (10, 16, 36)
R = 2                     # tuval cozunurlugu katsayisi (netlik)
KLASOR = os.path.dirname(os.path.abspath(__file__))
_ONB = {}


def ease(p):
    p = max(0.0, min(1.0, p))
    return p * p * (3 - 2 * p)


def lerp(a, b, p):
    return a + (b - a) * p


def _yol(plan, ad):
    return os.path.join(KLASOR, "ozel", f"{plan.get('foto_on', '')}{ad}.jpg")


def _tuval(plan, ad):
    anah = (plan.get("foto_on", ""), ad)
    if anah in _ONB:
        return _ONB[anah]
    im = Image.open(_yol(plan, ad)).convert("RGB")
    o = max(W / im.width, VH / im.height)
    bg0 = im.resize((int(im.width * o) + 2, int(im.height * o) + 2), Image.BILINEAR)
    bx, by = (bg0.width - W) // 2, (bg0.height - VH) // 2
    bg = bg0.crop((bx, by, bx + W, by + VH)).filter(ImageFilter.GaussianBlur(44))
    bg = Image.blend(bg, Image.new("RGB", (W, VH), BANT), 0.66)
    s = min(W * 0.86 / im.width, 640 / im.height)
    sw, sh_ = max(2, int(im.width * s)), max(2, int(im.height * s))
    gx, gy = (W - sw) // 2, 128 + (640 - sh_) // 2
    tuval = bg.resize((W * R, VH * R), Image.BILINEAR)
    on = im.resize((sw * R, sh_ * R), Image.LANCZOS)
    gol = Image.new("L", (on.width + 160, on.height + 160), 0)
    gol.paste(255, (80, 80, 80 + on.width, 80 + on.height))
    gol = gol.filter(ImageFilter.GaussianBlur(34)).point(lambda v: int(v * 0.7))
    tuval.paste((0, 0, 0), (gx * R - 80, gy * R - 80 + 24), gol)
    tuval.paste(on, (gx * R, gy * R))
    _ONB[anah] = (tuval, (gx, gy, sw, sh_), im.size, bg)
    return _ONB[anah]


def _cerceve(vp):
    """VH yuksekligindeki gorunumu 1920x1080 kareye koy; altta koyu altyazi seridi."""
    fr = Image.new("RGB", (W, H), BANT)
    fr.paste(vp, (0, 0))
    g = Image.new("L", (1, 44))
    for i in range(44):
        g.putpixel((0, i), int(255 * (i / 43)))
    g = g.resize((W, 44))
    fr.paste(Image.new("RGB", (W, 44), BANT), (0, VH - 44), g)
    return fr


def _nz(t):
    t = t.replace("İ", "i").replace("I", "ı").lower()
    t = t.translate(str.maketrans("çğıöşü", "cgiosu"))
    return "".join(c for c in t if c.isalnum())


_OCR = {}


def bul(plan, ad, ifade):
    """Gorselde ifadeyi OCR ile bul -> satir bazli kutular (kesir) listesi; yoksa None."""
    import json as _j
    import difflib
    if ad not in _OCR:
        yol = os.path.join(KLASOR, "ozel", f"ocr_{ad}.json")
        _OCR[ad] = _j.load(open(yol, encoding="utf-8")) if os.path.exists(yol) else []
    kel = _OCR[ad]
    hedef = [_nz(x) for x in ifade.split() if _nz(x)]
    n = len(hedef)
    norm = [_nz(k["t"]) for k in kel]
    for i in range(len(kel) - n + 1):
        ok = True
        for j in range(n):
            a, b = norm[i + j], hedef[j]
            if a != b and difflib.SequenceMatcher(None, a, b).ratio() < 0.78:
                ok = False
                break
        if ok:
            satirlar = {}
            for j in range(n):
                k = kel[i + j]
                b = k["b"]
                if k["s"] in satirlar:
                    o = satirlar[k["s"]]
                    satirlar[k["s"]] = [min(o[0], b[0]), min(o[1], b[1]), max(o[2], b[2]), max(o[3], b[3])]
                else:
                    satirlar[k["s"]] = list(b)
            return list(satirlar.values())
    return None


def gx_sw(rect):
    return rect[2]


def _kamera_durumlari(hedefler, rect, t0):
    """[(t_baslangic, z, cx, cy)] : kamera hedef anlarinda hedef kutuya gider. (ekran=1x koordinat)"""
    gx, gy, sw, sh_ = rect
    dur = [(0.0, 1.0, W / 2, VH / 2, None)]
    if hedefler:
        # okunabilirlik: acilista gorsel kucukse hemen makul bir yakinlikla basla (ilk hedefe dogru)
        z0 = max(1.0, min(1.9, W * 0.74 / gx_sw(rect)))
        if z0 > 1.12:
            k0 = hedefler[0]["kutu"]
            cx0 = gx + (k0[0] + k0[2]) / 2 * sw
            cy0 = gy + (k0[1] + k0[3]) / 2 * sh_
            cx0 = W / 2 + (cx0 - W / 2) * 0.6
            cy0 = VH / 2 + (cy0 - VH / 2) * 0.6
            cx0 = min(max(cx0, W / (2 * z0)), W - W / (2 * z0))
            cy0 = min(max(cy0, VH / (2 * z0)), VH - VH / (2 * z0))
            dur = [(0.0, z0, cx0, cy0, None)]
    for h in hedefler:
        k = h["kutu"]
        bx0, by0, bx1, by1 = gx + k[0] * sw, gy + k[1] * sh_, gx + k[2] * sw, gy + k[3] * sh_
        h["_kb"] = [(gx + q[0] * sw, gy + q[1] * sh_, gx + q[2] * sw, gy + q[3] * sh_) for q in (h.get("kutular") or [k])]
        bw, bh = max(8, bx1 - bx0), max(8, by1 - by0)
        z = h.get("z") or min(W * 0.78 / bw, VH * 0.42 / bh, 3.6)
        z = max(1.12, z)
        cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
        # hedef kutu ekranda (W/2, 0.40H) civarinda dursun
        ccy = cy + (VH * 0.5 - VH * 0.44) / z
        ccx = cx
        ccx = min(max(ccx, W / (2 * z)), W - W / (2 * z))
        ccy = min(max(ccy, VH / (2 * z)), VH - VH / (2 * z))
        dur.append((max(t0, h["t"]), z, ccx, ccy, (bx0, by0, bx1, by1)))
    return dur


GECIS = 0.95


def _kamera(dur, tl):
    z, cx, cy = dur[0][1], dur[0][2], dur[0][3]
    # yavas giris yakinlasmasi
    for i in range(1, len(dur)):
        t, z1, x1, y1, _ = dur[i]
        pz, px, py = dur[i - 1][1], dur[i - 1][2], dur[i - 1][3]
        if tl < t:
            break
        p = ease((tl - t) / GECIS)
        z, cx, cy = lerp(pz, z1, p), lerp(px, x1, p), lerp(py, y1, p)
        if tl < t + GECIS:
            return z, cx, cy, i, p
        z, cx, cy = z1, x1, y1
        son = (i, 1.0)
    else:
        pass
    idx = 0
    for i in range(1, len(dur)):
        if tl >= dur[i][0]:
            idx = i
    return z, cx, cy, idx, 1.0


def _vurgu(fr, dur, tl, z, cx, cy, idx, p, hedefler):
    """Aktif hedefin uzerine fosforlu isaretleyici (kamera donusumuyle)."""
    if idx <= 0:
        return fr
    h = hedefler[idx - 1]
    tur = h.get("vurgu", "sari")
    if tur == "yok":
        return fr
    if tur == "buyutec":
        import uzun_v3 as _V3
        bx0, by0, bx1, by1 = dur[idx][4]
        ax0, ay0 = (cx - W / (2 * z)), (cy - VH / (2 * z))
        mx, my = ((bx0 + bx1) / 2 - ax0) * z, ((by0 + by1) / 2 - ay0) * z
        tg = tl - dur[idx][0]
        a = ease((tg - 0.5) / 0.4)
        full = Image.new("RGB", (W, H), BANT)
        full.paste(fr, (0, 0))
        full = _V3.buyutec(full, (mx, my), 190, 1.8, a)
        return full.crop((0, 0, W, VH))
    kb = h.get("_kb") or [dur[idx][4]]
    ax0, ay0 = (cx - W / (2 * z)), (cy - VH / (2 * z))
    def ek(x, y):
        return (x - ax0) * z, (y - ay0) * z
    tg = tl - dur[idx][0]
    n = len(kb)
    sure = 0.5 + 0.45 * n
    s = ease((tg - 0.7) / sure)          # kamera varinca isaretleyici kelime kelime soldan saga cizilir
    if s <= 0.01:
        return fr
    ov = Image.new("RGBA", (W, VH), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    pad = 6 * z
    genis = [max(1.0, (b[2] - b[0])) for b in kb]
    toplam = sum(genis)
    kal = s * toplam
    for b, gw in zip(kb, genis):
        if kal <= 0:
            break
        x0, y0 = ek(b[0], b[1])
        x1, y1 = ek(b[2], b[3])
        x0, y0, x1, y1 = x0 - pad, y0 - pad * 0.5, x1 + pad, y1 + pad * 0.5
        oran = min(1.0, kal / gw)
        kal -= gw
        xs = x0 + (x1 - x0) * oran
        if tur == "cizgi":
            d.rounded_rectangle([x0, y1 - 9, xs, y1 - 2], radius=4, fill=(255, 205, 40, 255))
        else:
            d.rounded_rectangle([x0, y0, xs, y1], radius=8, fill=(255, 214, 10, 105))
    fr = fr.convert("RGBA")
    fr.alpha_composite(ov)
    return fr.convert("RGB")


def _imlec(d, x, y, bas=1.0):
    pts = [(0, 0), (0, 38), (10, 29), (17, 45), (25, 41), (18, 26), (31, 26)]
    pts = [(x + a * bas, y + b * bas) for a, b in pts]
    d.polygon([(a + 3, b + 4) for a, b in pts], fill=(0, 0, 0, 110))
    d.polygon(pts, fill=(255, 255, 255, 255), outline=(15, 15, 20, 255))


def _arama_ui(sh, plan, tl, tuval_bilgi):
    """Arama cubugu yazma + fare tiklama. (kare, intro_bitis) dondurur. kare: RGB 1920x1080"""
    sorgu = sh["arama"]["sorgu"]
    hiz = 0.095
    y0 = 0.45
    te = y0 + len(sorgu) * hiz + 0.45          # enter
    tc = te + 1.75                             # fare tiklamasi
    tz = tc + 0.9                              # genisleme bitisi
    tuval, (gx, gy, sw, sh_), (iw, ih), bgv = tuval_bilgi
    fr = Image.new("RGB", (W, H), BANT)
    # hafif yatay ucgen arka isik
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for i in range(0, H, 6):
        od.line([(0, i), (W, i)], fill=(30, 60, 120, int(40 * (1 - i / H))), width=6)
    fr = Image.alpha_composite(fr.convert("RGBA"), ov).convert("RGB")
    d = ImageDraw.Draw(fr, "RGBA")
    bar_w, bar_h = 1180, 104
    yb = lerp(330, 130, ease((tl - te - 0.1) / 0.55))
    bx0 = (W - bar_w) // 2
    d.rounded_rectangle([bx0 + 6, yb - bar_h // 2 + 12, bx0 + bar_w + 6, yb + bar_h // 2 + 12], radius=52, fill=(0, 0, 0, 90))
    d.rounded_rectangle([bx0, yb - bar_h // 2, bx0 + bar_w, yb + bar_h // 2], radius=52, fill=(250, 250, 252, 255))
    # buyutec
    mx, my = bx0 + 62, yb
    d.ellipse([mx - 17, my - 20, mx + 17, my + 14], outline=(110, 118, 135, 255), width=6)
    d.line([(mx + 12, my + 10), (mx + 26, my + 25)], fill=(110, 118, 135, 255), width=7)
    f = E.kalin(50) if hasattr(E, "kalin") else E.anton(50)
    n = int(max(0, min(len(sorgu), (tl - y0) / hiz)))
    yazi = sorgu[:n]
    d.text((bx0 + 120, yb), yazi, font=f, fill=(32, 36, 48, 255), anchor="lm")
    tw = d.textlength(yazi, font=f)
    if (tl < te + 0.2) and (int(tl * 2.4) % 2 == 0 or n < len(sorgu)):
        d.rectangle([bx0 + 124 + tw, yb - 28, bx0 + 128 + tw, yb + 28], fill=(32, 36, 48, 255))
    # sonuc karti
    kx, ky, ksw = None, None, None
    if tl > te + 0.35:
        pa = ease((tl - te - 0.35) / 0.45)
        kh = 440
        kw = int(kh * iw / ih)
        kw = min(kw, 1500)
        kh = int(kw * ih / iw)
        cx0, cy0 = (W - kw) // 2, 250 + int((1 - pa) * 60)
        kart = tuval.resize((W, VH), Image.BILINEAR).crop((gx, gy, gx + sw, gy + sh_)).resize((kw, kh), Image.LANCZOS)
        # genisleme (tiklamadan sonra)
        ge = ease((tl - tc - 0.12) / 0.75)
        if ge > 0:
            fr.paste(Image.blend(fr.crop((0, 0, W, VH)), bgv, ge), (0, 0))
        if ge > 0:
            nx0, ny0, nw, nh = gx, gy, sw, sh_
            cx0, cy0 = int(lerp(cx0, nx0, ge)), int(lerp(cy0, ny0, ge))
            kw2, kh2 = int(lerp(kw, nw, ge)), int(lerp(kh, nh, ge))
            kart = kart.resize((max(2, kw2), max(2, kh2)), Image.LANCZOS)
            kw, kh = kw2, kh2
        k2 = kart.convert("RGBA")
        k2.putalpha(int(255 * pa))
        gol = Image.new("RGBA", (kw + 80, kh + 80), (0, 0, 0, 0))
        ImageDraw.Draw(gol).rounded_rectangle([40, 52, 40 + kw, 52 + kh], radius=12, fill=(0, 0, 0, int(120 * pa)))
        gol = gol.filter(ImageFilter.GaussianBlur(16))
        fr = fr.convert("RGBA")
        fr.alpha_composite(gol, (cx0 - 40, cy0 - 40))
        fr.alpha_composite(k2, (cx0, cy0))
        fr = fr.convert("RGB")
        kx, ky, ksw = cx0, cy0, (kw, kh)
        # tiklama halkasi
        if tc <= tl < tc + 0.5:
            r = 18 + 70 * ((tl - tc) / 0.5)
            ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            rx, ry = cx0 + kw // 2, cy0 + kh // 3
            ImageDraw.Draw(ring).ellipse([rx - r, ry - r, rx + r, ry + r], outline=(255, 214, 10, int(220 * (1 - (tl - tc) / 0.5))), width=6)
            fr = Image.alpha_composite(fr.convert("RGBA"), ring).convert("RGB")
        # fare imleci
        ti = te + 0.7
        if tl >= ti and tl < tz + 0.4:
            hedef = (cx0 + kw // 2 if ge < 0.01 else gx + sw // 2, (cy0 + kh // 3))
            bas = (W - 360, 640)
            e = ease((tl - ti) / (tc - ti))
            ix, iy = lerp(bas[0], hedef[0], e), lerp(bas[1], hedef[1], e)
            if tl > tc + 0.1:
                ix, iy = hedef
                iy -= 0 + 40 * ease((tl - tc - 0.12) / 0.75)
            imm = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            _imlec(ImageDraw.Draw(imm), ix, iy, 1.25 if abs(tl - tc) > 0.08 else 1.1)
            a = 1.0 if tl < tz else max(0.0, 1 - (tl - tz) / 0.4)
            if a < 1.0:
                imm.putalpha(imm.getchannel("A").point(lambda v: int(v * a)))
            fr = Image.alpha_composite(fr.convert("RGBA"), imm).convert("RGB")
    return fr, tz + 0.15


def sfx_olaylari(sh, bas):
    """Mutlak zamanli ses olaylari [(sn, ad, seviye)] (shot basindan 'bas' itibaren)."""
    ol = []
    if sh.get("arama"):
        sorgu = sh["arama"]["sorgu"]
        hiz, y0 = 0.095, 0.45
        for i, ch in enumerate(sorgu):
            ol.append((bas + y0 + i * hiz, f"klavye{i % 3 + 1}", 0.55 if ch != " " else 0.7))
        te = y0 + len(sorgu) * hiz + 0.45
        ol.append((bas + te, "klavye_enter", 0.7))
        ol.append((bas + te + 1.75, "fare", 0.8))
    return ol


def zoom_kare(sh, tl, plan):
    zs = sh.get("zoom") or {}
    ar = sh.get("arama")
    ad = (ar or {}).get("sonuc") or zs.get("g")
    tuval_bilgi = _tuval(plan, ad)
    tuval, rect, boy, _bg = tuval_bilgi
    hedefler = list((ar or zs).get("hedefler", []))
    t_intro = 0.0
    if ar:
        fr, t_intro = _arama_ui(sh, plan, tl, tuval_bilgi)
        if tl < t_intro:
            return fr
    for h in hedefler:
        h.setdefault("t", 0.8)
        if h.get("bul") and not h.get("kutular"):
            bk = bul(plan, ad, h["bul"])
            if bk:
                pad = 0.004
                h["kutular"] = [[b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad] for b in bk]
                h["kutu"] = [min(b[0] for b in h["kutular"]), min(b[1] for b in h["kutular"]),
                             max(b[2] for b in h["kutular"]), max(b[3] for b in h["kutular"])]
            else:
                print("UYARI: OCR ifadesi bulunamadi:", ad, h["bul"])
    dur = _kamera_durumlari([dict(h, t=max(h["t"], t_intro + 0.1)) for h in hedefler], rect, t_intro)
    z, cx, cy, idx, p = _kamera(dur, tl)
    # yavas "nefes" yakinlasmasi: ilk hedefe kadar tam gorsel hafifce yaklasir
    if idx == 0:
        z = dur[0][1] * (1.0 + 0.025 * ease((tl - t_intro) / 4.0))
    cw, ch = W / z, VH / z
    x0, y0 = cx - cw / 2, cy - ch / 2
    fr = tuval.resize((W, VH), Image.BICUBIC, box=(x0 * R, y0 * R, (x0 + cw) * R, (y0 + ch) * R))
    fr = _vurgu(fr, dur, tl, z, cx, cy, idx, p, hedefler)
    return _cerceve(fr)
