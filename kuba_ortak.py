"""Kuba Short'u: ortak cizim yardimcilari (harita izdusumu, bayraklar, yazi blogu + sari vurgu kutulari)."""
import os
import json
import math
from PIL import Image, ImageDraw, ImageFilter
import efektler as E

K = os.path.dirname(os.path.abspath(__file__))
G, Y = 1080, 1920

# ---- Karayip haritasi izdusumu (Havana-Florida bolgesi)
LON0, LON1, LAT0, LAT1 = -85.8, -73.2, 19.3, 27.7
PXD = G / (LON1 - LON0)
PYD = PXD / math.cos(math.radians(23.5))
MAP_Y0 = 470
MAP_H = int((LAT1 - LAT0) * PYD)


def proj(lon, lat):
    return ((lon - LON0) * PXD, MAP_Y0 + (LAT1 - lat) * PYD)


HAVANA = (-82.36, 23.14)
KEYWEST = (-81.78, 24.55)
MIAMI = (-80.19, 25.77)
GUANTANAMO = (-75.15, 19.9)

KIRMIZI = (226, 72, 61)
ALTIN = E.ALTIN
BEYAZ = (244, 241, 232)
MAVI = (46, 112, 230)


def _yildiz(d, cx, cy, r, renk, ic=0.382):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * ic
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=renk)


def bayrak_abd(w, h):
    s = 4
    im = Image.new("RGBA", (w * s, h * s), (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    sh = h * s / 13
    for i in range(13):
        d.rectangle((0, i * sh, w * s, (i + 1) * sh), fill=(178, 34, 52) if i % 2 == 0 else (255, 255, 255))
    cw, ch = w * s * 0.42, sh * 7
    d.rectangle((0, 0, cw, ch), fill=(60, 59, 110))
    for r in range(4):
        for c in range(5):
            _yildiz(d, cw * (c + 0.5) / 5, ch * (r + 0.5) / 4, sh * 0.42, (255, 255, 255))
    return im.resize((w, h), Image.LANCZOS)


def bayrak_kuba(w, h):
    s = 4
    im = Image.new("RGBA", (w * s, h * s), (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    sh = h * s / 5
    for i in range(5):
        d.rectangle((0, i * sh, w * s, (i + 1) * sh), fill=(0, 42, 142) if i % 2 == 0 else (255, 255, 255))
    tw = h * s * 0.866
    d.polygon([(0, 0), (tw, h * s / 2), (0, h * s)], fill=(207, 20, 43))
    _yildiz(d, tw * 0.36, h * s / 2, h * s * 0.17, (255, 255, 255))
    return im.resize((w, h), Image.LANCZOS)


def _yuvarlat(im, r):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=r, fill=255)
    out = im.copy()
    out.putalpha(m)
    return out


def bayrak_cip(ulke, w=150, h=100, etiket=True, parilti=0):
    """Yuvarlak koseli, beyaz cerceveli bayrak + altinda kisa ad. RGBA doner."""
    fl = bayrak_abd(w, h) if ulke == "abd" else bayrak_kuba(w, h)
    fl = _yuvarlat(fl, 12)
    ek = 44 if etiket else 0
    pad = 14
    im = Image.new("RGBA", (w + 2 * pad + 20, h + ek + 2 * pad + 20), (0, 0, 0, 0))
    gl = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(gl).rounded_rectangle((pad + 6, pad + 10, pad + w + 6, pad + h + 10), radius=14, fill=(0, 0, 0, 170))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((pad - 6, pad - 6, pad + w + 6, pad + h + 6), radius=18, fill=(244, 241, 232, 255))
    im.alpha_composite(fl, (pad, pad))
    if etiket:
        ad = "ABD" if ulke == "abd" else "KÜBA"
        d.text((pad + w // 2, pad + h + 28), ad, font=E.anton(34), fill=BEYAZ + (255,), anchor="mm", stroke_width=5, stroke_fill=(5, 10, 24, 255))
    return im


def kara_veri():
    yol = os.path.join(K, "kuba", "harita50.json")
    if os.path.exists(yol):
        return json.load(open(yol, encoding="utf-8"))
    h = json.load(open(os.path.join(K, "harita_veri.json"), encoding="utf-8"))["kaba"]
    return {k: h[k] for k in ("192", "840", "044", "332", "214", "388", "484") if k in h}


def harita_taban(ss=2):
    """Koyu lacivert deniz + kara kutleleri; Havana-Florida bolgesi. (G x Y) RGBA, ss kat ornekleme."""
    W, H = G * ss, Y * ss
    im = Image.new("RGB", (W, H), (7, 16, 36))
    px = im.load()
    # dikey gradyan
    gr = Image.new("RGB", (1, Y))
    for y in range(Y):
        t = y / Y
        gr.putpixel((0, y), (int(7 + 10 * (1 - abs(t - 0.45) * 2)), int(16 + 22 * (1 - abs(t - 0.45) * 2)), int(36 + 34 * (1 - abs(t - 0.45) * 2))))
    im = gr.resize((W, H), Image.BILINEAR)
    d = ImageDraw.Draw(im, "RGBA")
    # enlem-boylam izgarasi
    for lon in range(-86, -72):
        x, _ = proj(lon, 0)
        d.line([(x * ss, MAP_Y0 * ss), (x * ss, (MAP_Y0 + MAP_H) * ss)], fill=(90, 120, 170, 34), width=2)
    for lat in range(20, 28):
        _, yy = proj(0, lat)
        d.line([(0, yy * ss), (W, yy * ss)], fill=(90, 120, 170, 34), width=2)
    veri = kara_veri()
    renk = {"192": ((58, 84, 128), (140, 172, 225)), "840": ((30, 46, 78), (86, 112, 160))}
    for kod, ulke in veri.items():
        dolgu, kenar = renk.get(kod, ((27, 41, 70), (74, 98, 140)))
        for poly in ulke["p"]:
            ring = poly[0]
            pts = [(proj(lo, la)[0] * ss, proj(lo, la)[1] * ss) for lo, la in ring]
            if len(pts) < 3:
                continue
            d.polygon(pts, fill=dolgu + (255,))
            d.line(pts + [pts[0]], fill=kenar + (255,), width=3 * ss // 2 + 1, joint="curve")
    im = im.resize((G, Y), Image.LANCZOS).convert("RGBA")
    d2 = ImageDraw.Draw(im)
    etk = [("KÜBA", (-78.4, 22.25), 64, (235, 240, 250)), ("FLORİDA", (-81.3, 27.0), 40, (130, 155, 195)), ("BAHAMALAR", (-77.2, 25.7), 26, (105, 128, 168)),
           ("HAİTİ", (-72.9, 19.7), 26, (105, 128, 168)), ("MEKSİKA", (-85.1, 21.2), 28, (105, 128, 168))]
    for ad, (lo, la), b, rn in etk:
        x, yy = proj(lo, la)
        d2.text((x, yy), ad, font=E.anton(b), fill=rn + (255,), anchor="mm", stroke_width=4, stroke_fill=(5, 10, 24, 255))
    return im


# ---- yazi blogu + sari vurgu kutulari

def _kelimeler(metin):
    out, vurgu = [], False
    for k in metin.split():
        bas = k.startswith("*")
        if bas:
            vurgu = True
            k = k[1:]
        son = k.rstrip(".,;:!?”\"'").endswith("*")
        k = k.replace("*", "")
        out.append((k, vurgu))
        if son:
            vurgu = False
    return out


def yazi_blogu(d, x0, y0, metin, font, en, renk=BEYAZ, vurgu_renk=ALTIN, aralik=1.22, kontur=0):
    """Satir kaydirir, ciz; vurgulu (*...*) kelime dizileri icin kutular dondurur: [(x0,y0,x1,y1)], ve blogun alt y'si."""
    words = _kelimeler(metin)
    bosluk = d.textlength(" ", font=font)
    satirlar, cur, w = [], [], 0
    for k, v in words:
        kw = d.textlength(k, font=font)
        ek = kw if not cur else bosluk + kw
        if cur and w + ek > en:
            satirlar.append(cur)
            cur, w = [], 0
            ek = kw
        cur.append((k, v, kw))
        w += ek
    if cur:
        satirlar.append(cur)
    asc, desc = font.getmetrics()
    lh = int((asc + desc) * aralik)
    kutular = []
    y = y0
    for sat in satirlar:
        base = y + asc
        x = x0
        run = None
        for k, v, kw in sat:
            d.text((x, base), k, font=font, fill=(vurgu_renk if v else renk) + (255,), anchor="ls", stroke_width=kontur, stroke_fill=(5, 10, 24, 255))
            if v:
                run = [x, x + kw] if run is None else [run[0], x + kw]
            elif run is not None:
                kutular.append((run[0] - 8, base - asc * 0.92, run[1] + 8, base + desc * 0.55))
                run = None
            x += kw + bosluk
        if run is not None:
            kutular.append((run[0] - 8, base - asc * 0.92, run[1] + 8, base + desc * 0.55))
        y += lh
    return [tuple(int(round(v)) for v in kt) for kt in kutular], y


def ad_etiketi(im, xy, ad, rol, renk=(33, 99, 214)):
    """Kucuk mavi isim etiketi (kisi/kurum)."""
    d = ImageDraw.Draw(im)
    f1, f2 = E.anton(34), E.anton(24)
    w = int(max(d.textlength(ad, font=f1), d.textlength(rol, font=f2))) + 44
    h = 84
    x, y = xy
    d.rounded_rectangle((x + 4, y + 6, x + w + 4, y + h + 6), radius=14, fill=(0, 0, 0, 120))
    d.rounded_rectangle((x, y, x + w, y + h), radius=14, fill=renk + (255,), outline=(255, 255, 255, 255), width=3)
    d.text((x + 22, y + 10), ad, font=f1, fill=(255, 255, 255, 255))
    d.text((x + 22, y + 50), rol, font=f2, fill=(205, 224, 255, 255))


def koyu_zemin():
    gr = Image.new("RGB", (1, Y))
    for y in range(Y):
        t = y / Y
        k = 1 - abs(t - 0.42) * 1.7
        k = max(0, k)
        gr.putpixel((0, y), (int(8 + 8 * k), int(16 + 20 * k), int(38 + 30 * k)))
    return gr.resize((G, Y), Image.BILINEAR).convert("RGBA")


def foto_karti(yol, kutu_boyut, kirp=None, r=34, cerceve=(244, 241, 232)):
    """Fotografi kutu_boyut=(w,h) icine kirparak yerlestirir; yuvarlak koseli, acik cerceveli kart (RGBA)."""
    im = Image.open(yol).convert("RGB")
    if kirp:
        im = im.crop(kirp)
    w, h = kutu_boyut
    oran = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * oran) + 1, int(im.height * oran) + 1), Image.LANCZOS)
    x0, y0 = (im.width - w) // 2, (im.height - h) // 2
    im = im.crop((x0, y0, x0 + w, y0 + h))
    pad = 10
    out = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle((0, 0, out.width - 1, out.height - 1), radius=r + 6, fill=cerceve + (255,))
    out.alpha_composite(_yuvarlat(im.convert("RGBA"), r), (pad, pad))
    return out


def golgeli(taban, kart, xy, golge=(0, 0, 0, 170), bulaniklik=16, kayma=(8, 14)):
    gl = Image.new("RGBA", taban.size, (0, 0, 0, 0))
    m = kart.getchannel("A")
    blok = Image.new("RGBA", kart.size, golge)
    blok.putalpha(m.point(lambda v: int(v * golge[3] / 255)))
    gl.alpha_composite(blok, (xy[0] + kayma[0], xy[1] + kayma[1]))
    taban.alpha_composite(gl.filter(ImageFilter.GaussianBlur(bulaniklik)))
    taban.alpha_composite(kart, xy)
