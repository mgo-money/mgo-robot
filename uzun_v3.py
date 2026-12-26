"""Uzun video v3 eklentileri: TELEFON sahnesi (gercek telefon fotosunun ekranina arama yazilir),
BUYUTEC vurgusu, FLAS gecisi, ekran golgesi.
Plan: {"tel": {"sorgu": "...", "sonuclar": ["...", ...], "g": "telefon", "arka": "zk_telefon"}}
"""
import math
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import efektler as E

W, H = 1920, 1080
KLASOR = os.path.dirname(os.path.abspath(__file__))
# telefon fotosundaki beyaz ekranin 4 kosesi (sol-ust, sol-alt, sag-alt, sag-ust)
EKRAN = np.float32([[333, 209], [302, 1124], [696, 1158], [732, 247]])
_ON = {}


def ease(p):
    p = max(0.0, min(1.0, p))
    return p * p * (3 - 2 * p)


def lerp(a, b, p):
    return a + (b - a) * p


def _tel_tuval():
    if "tel" not in _ON:
        im = cv2.imread(os.path.join(KLASOR, "ozel", "zk_telefon.jpg"))
        yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        xx = np.linspace(0, 1, W, dtype=np.float32)[None, :, None]
        a0 = np.array([30, 22, 12], np.float32)   # BGR
        a1 = np.array([78, 52, 24], np.float32)
        bg = (a0 + (a1 - a0) * (0.5 * yy + 0.5 * xx)).astype(np.uint8)
        _ON["tel"] = (im, bg)
    return _ON["tel"]


def _ui(sh, tl):
    """400x940 telefon ekrani arayuzu (marka yok)."""
    uw, uh = 440, 980
    t = sh["tel"]
    sorgu = t["sorgu"]
    hiz, y0 = 0.11, 0.9
    ui = Image.new("RGB", (uw, uh), (247, 248, 251))
    d = ImageDraw.Draw(ui)
    d.rectangle([0, 0, uw, 150], fill=(255, 255, 255))
    d.rounded_rectangle([22, 78, uw - 22, 138], radius=30, fill=(236, 239, 245))
    d.ellipse([40, 94, 62, 116], outline=(120, 128, 145), width=4)
    d.line([(58, 112), (68, 124)], fill=(120, 128, 145), width=4)
    f = E.kalin(30)
    n = int(max(0, min(len(sorgu), (tl - y0) / hiz)))
    yz = sorgu[:n]
    d.text((82, 108), yz, font=f, fill=(30, 34, 46), anchor="lm")
    tw = d.textlength(yz, font=f)
    if n < len(sorgu) or int(tl * 2.4) % 2 == 0:
        d.rectangle([84 + tw, 90, 87 + tw, 126], fill=(30, 34, 46))
    te = y0 + len(sorgu) * hiz + 0.5
    sonuc = t.get("sonuclar", [])
    for i, s in enumerate(sonuc):
        a = ease((tl - te - 0.25 * i) / 0.4)
        if a <= 0:
            continue
        yy = 170 + i * 150 + int((1 - a) * 40)
        col = tuple(int(255 - (255 - c) * a) for c in (255, 255, 255))
        d.rounded_rectangle([20, yy, uw - 20, yy + 130], radius=16, fill=(255, 255, 255), outline=(225, 229, 238), width=2)
        d.rounded_rectangle([34, yy + 16, 34 + 98, yy + 114], radius=10, fill=(int(60 + 40 * i), 110 + 25 * i, 200 - 30 * i))
        d.text((148, yy + 40), s, font=E.kalin(24), fill=(28, 32, 44), anchor="lm")
        d.rounded_rectangle([148, yy + 70, 148 + 190 - 20 * i, yy + 82], radius=5, fill=(222, 226, 235))
        d.rounded_rectangle([148, yy + 92, 148 + 130 + 15 * i, yy + 102], radius=5, fill=(232, 235, 242))
    return ui, te


def tel_kare(sh, tl, plan):
    im, bg = _tel_tuval()
    ui, te = _ui(sh, tl)
    uw, uh = ui.size
    src = np.float32([[0, 0], [0, uh], [uw, uh], [uw, 0]])
    Mx = cv2.getPerspectiveTransform(src, EKRAN)
    ui_np = cv2.cvtColor(np.array(ui), cv2.COLOR_RGB2BGR)
    wp = cv2.warpPerspective(ui_np, Mx, (im.shape[1], im.shape[0]), flags=cv2.INTER_AREA)
    maske = np.zeros(im.shape[:2], np.uint8)
    cv2.fillConvexPoly(maske, EKRAN.astype(np.int32), 255)
    maske = cv2.erode(maske, np.ones((5, 5), np.uint8))
    kar = cv2.GaussianBlur(maske, (0, 0), 1.2)[..., None].astype(np.float32) / 255
    # ekran parlakligi: telefonun ekrandaki hafif isik gradyani
    comp = (im * (1 - kar) + wp * kar).astype(np.uint8)
    # kamera: yavas yaklasma, ekrana dogru
    e = ease(tl / 6.0)
    z = 1.3 + 0.55 * e
    z0h = H / im.shape[0]
    vw, vh = im.shape[1] / z, im.shape[0] / z
    cx = lerp(520, 515, e)
    cy = lerp(720, 690, e)
    x0 = min(max(cx - vw / 2, 0), im.shape[1] - vw)
    y0 = min(max(cy - vh / 2, 0), im.shape[0] - vh)
    sc = z0h * z
    M2 = np.float32([[sc, 0, -x0 * sc], [0, sc, -y0 * sc]])
    tw_ = int(vw * sc)
    foto = cv2.warpAffine(comp, M2, (tw_, H), flags=cv2.INTER_LINEAR)
    sahne = bg.copy()
    ox = 1300 - tw_ // 2
    a = np.ones((H, tw_), np.float32)
    k = 70
    for i in range(k):
        a[:, i] *= i / k
        a[:, tw_ - 1 - i] *= i / k
    a = a[..., None]
    reg = sahne[:, ox:ox + tw_].astype(np.float32)
    sahne[:, ox:ox + tw_] = (reg * (1 - a) + foto.astype(np.float32) * a).astype(np.uint8)
    out = Image.fromarray(cv2.cvtColor(sahne, cv2.COLOR_BGR2RGB))
    # sol tarafa buyuk soru metni (varsa)
    b = sh["tel"].get("baslik")
    if b:
        a = ease((tl - 0.3) / 0.5)
        if a > 0:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dd = ImageDraw.Draw(lay)
            f = E.anton(88)
            for i, satir in enumerate(b.split("\n")):
                dd.text((120 - int((1 - a) * 80), 330 + i * 110), satir, font=f, fill=(255, 214, 10, int(255 * a)))
            out = Image.alpha_composite(out.convert("RGBA"), lay).convert("RGB")
    return out


def tel_sfx(sh, bas):
    t = sh["tel"]
    sorgu = t["sorgu"]
    hiz, y0 = 0.11, 0.9
    ol = []
    for i, ch in enumerate(sorgu):
        ol.append((bas + y0 + i * hiz, f"klavye{i % 3 + 1}", 0.55 if ch != " " else 0.7))
    te = y0 + len(sorgu) * hiz
    ol.append((bas + te + 0.1, "klavye_enter", 0.7))
    for i in range(len(t.get("sonuclar", []))):
        ol.append((bas + te + 0.5 + 0.25 * i, "pop", 0.5))
    return ol


def buyutec(fr, merkez, yaricap=210, buyutme=1.9, a=1.0):
    """fr (RGB PIL) uzerine merkez (x,y) noktasinda buyutec. Kaynak: fr'nin kendisi."""
    if a <= 0.01:
        return fr
    cx, cy = merkez
    r = int(yaricap * (0.6 + 0.4 * min(1, a)))
    bw = int(2 * r / buyutme)
    x0, y0 = int(cx - bw / 2), int(cy - bw / 2)
    x0 = min(max(0, x0), W - bw)
    y0 = min(max(0, y0), H - bw)
    parca = fr.crop((x0, y0, x0 + bw, y0 + bw)).resize((2 * r, 2 * r), Image.LANCZOS)
    m = Image.new("L", (8 * r, 8 * r), 0)
    ImageDraw.Draw(m).ellipse([0, 0, 8 * r - 1, 8 * r - 1], fill=255)
    m = m.resize((2 * r, 2 * r), Image.LANCZOS)
    ov = Image.new("RGBA", (2 * r + 140, 2 * r + 140), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    ox, oy = 70, 70
    # sap
    ang = math.radians(48)
    sx, sy = ox + r + int(math.cos(ang) * r), oy + r + int(math.sin(ang) * r)
    d.line([(sx, sy), (sx + 55, sy + 55)], fill=(40, 40, 46, 255), width=26)
    gol = Image.new("RGBA", ov.size, (0, 0, 0, 0))
    ImageDraw.Draw(gol).ellipse([ox + 10, oy + 22, ox + 2 * r + 10, oy + 2 * r + 22], fill=(0, 0, 0, 130))
    gol = gol.filter(ImageFilter.GaussianBlur(14))
    ov = Image.alpha_composite(gol, ov)
    ov.paste(parca, (ox, oy), m)
    d = ImageDraw.Draw(ov)
    d.ellipse([ox - 6, oy - 6, ox + 2 * r + 6, oy + 2 * r + 6], outline=(255, 205, 40, 255), width=10)
    d.ellipse([ox + 4, oy + 4, ox + 2 * r - 4, oy + 2 * r - 4], outline=(255, 255, 255, 90), width=3)
    if a < 1:
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * a)))
    out = fr.convert("RGBA")
    out.alpha_composite(ov, (int(cx - r - ox), int(cy - r - oy)))
    return out.convert("RGB")


def flas(img, t, sinirlar, guc=0.75, sure=0.22):
    """Sahne sinirlarinda beyaz flas (hizli sonumlenen)."""
    for b in sinirlar:
        d = t - b
        if -0.06 <= d < sure:
            if d < 0:
                a = (d + 0.06) / 0.06
            else:
                a = 1 - d / sure
            a = max(0.0, min(1.0, a)) ** 1.5 * guc
            if a > 0.01:
                return Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), a)
    return img


# ------------------------------------------------------------------ KANAL SAYFASI (abone ol + zil)
_KF = {}


def _font(ad, b):
    k = (ad, b)
    if k not in _KF:
        _KF[k] = E.anton(b) if ad == "a" else E.kalin(b)
    return _KF[k]


def _zil(d, cx, cy, r, renk, aci=0.0):
    """Basit zil simgesi (aci: sallanma derecesi)."""
    ov = Image.new("RGBA", (4 * r, 4 * r), (0, 0, 0, 0))
    o = ImageDraw.Draw(ov)
    c = 2 * r
    o.pieslice([c - r * 0.8, c - r * 1.0, c + r * 0.8, c + r * 0.6], 180, 360, fill=renk)
    o.polygon([(c - r * 0.8, c - r * 0.2), (c + r * 0.8, c - r * 0.2), (c + r * 1.0, c + r * 0.6), (c - r * 1.0, c + r * 0.6)], fill=renk)
    o.ellipse([c - r * 0.22, c + r * 0.6, c + r * 0.22, c + r * 1.0], fill=renk)
    o.ellipse([c - r * 0.12, c - r * 1.2, c + r * 0.12, c - r * 0.95], fill=renk)
    ov = ov.rotate(aci, resample=Image.BICUBIC, center=(c, c - r * 1.2))
    return ov, (cx - c, cy - c)


def kanal_kare(sh, tl, plan):
    """Gercek kanal sayfasi ekran goruntusu uzerinde: imlec Abone ol'a tiklar, sonra zile."""
    from uzun_zoom import _imlec
    if "kanal" not in _ON:
        _ON["kanal"] = Image.open(os.path.join(KLASOR, "ozel", "zk_kanal.jpg")).convert("RGB")
    pg = _ON["kanal"]
    sc = 800 / pg.height
    pw, ph = int(pg.width * sc), 800
    ox, oy = (W - pw) // 2, 0
    zoom = 1.0 + 0.04 * ease(tl / 6.0)
    fr = Image.new("RGB", (W, H), (10, 14, 28))
    gy = Image.new("RGB", (W, H))
    gd = ImageDraw.Draw(gy)
    for y in range(0, H, 4):
        k = y / H
        gd.rectangle([0, y, W, y + 4], fill=(int(10 + 14 * k), int(18 + 22 * k), int(44 + 40 * k)))
    fr = gy
    # sayfa golgesi
    gol = Image.new("RGBA", (pw + 120, ph + 120), (0, 0, 0, 0))
    ImageDraw.Draw(gol).rounded_rectangle([60, 70, 60 + pw, 70 + ph], radius=26, fill=(0, 0, 0, 170))
    gol = gol.filter(ImageFilter.GaussianBlur(26))
    fr = fr.convert("RGBA")
    fr.alpha_composite(gol, (ox - 60, oy - 30))
    sayfa = pg.resize((pw, ph), Image.LANCZOS).convert("RGBA")
    d = ImageDraw.Draw(sayfa, "RGBA")
    # buton alani (goruntu koordinati -> sayfa)
    bx0, by0, bx1, by1 = int(48 * sc), int(800 * sc), int(1272 * sc), int(918 * sc)
    t_k1, t_k2 = 2.6, 4.9
    zx, zy = 0, 0
    abone = tl >= t_k1
    if abone:
        d.rectangle([bx0 - 4, by0 - 4, bx1 + 4, by1 + 4], fill=(255, 255, 255, 255))
        w = int((bx1 - bx0) * 0.80)
        d.rounded_rectangle([bx0, by0, bx0 + w, by1], radius=(by1 - by0) // 2, fill=(236, 236, 240, 255))
        d.text((bx0 + w // 2 - 20, (by0 + by1) // 2 + 2), "Abone olundu", font=_font("k", 40), fill=(20, 20, 24), anchor="mm")
        zr = (by1 - by0) // 2
        zx, zy = bx0 + w + 20 + zr, (by0 + by1) // 2
        d.ellipse([zx - zr, zy - zr, zx + zr, zy + zr], fill=(236, 236, 240, 255))
        aci = 0.0
        if tl >= t_k2:
            aci = 24 * math.sin((tl - t_k2) * 22) * max(0.0, 1 - (tl - t_k2) / 1.1)
        ov, pos = _zil(d, zx, zy, 24, (20, 20, 24, 255), aci)
        sayfa.alpha_composite(ov, (max(0, pos[0]), max(0, pos[1])))
        d = ImageDraw.Draw(sayfa, "RGBA")
    if tl >= t_k2 + 0.15:
        m = ease((tl - t_k2 - 0.15) / 0.3)
        mx, my = zx - 390, zy - 330 + int((1 - m) * 20)
        d.rounded_rectangle([mx, my, mx + 440, my + 230], radius=22, fill=(34, 34, 40, int(250 * m)))
        for i, (txt, sec) in enumerate((("Tümü", True), ("Kişiselleştirilmiş", False), ("Hiçbiri", False))):
            yy = my + 42 + i * 70
            if sec:
                d.ellipse([mx + 26, yy - 14, mx + 54, yy + 14], fill=(214, 172, 72, int(255 * m)))
            d.text((mx + 80, yy), txt, font=_font("k", 32), fill=(240, 240, 245, int(255 * m)), anchor="lm")
    if zoom > 1.001:
        sayfa = sayfa.resize((int(pw * zoom), int(ph * zoom)), Image.LANCZOS)
    mask = Image.new("L", sayfa.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, sayfa.width, sayfa.height], radius=26, fill=255)
    px, py = (W - sayfa.width) // 2, oy
    fr.paste(sayfa, (px, py), mask)
    # imlec yolu (sayfa koordinatlarindan ekrana)
    z = zoom
    def ek(x, y):
        return px + x * z, py + y * z
    p0 = (W - 340, 940)
    pa = ek((bx0 + bx1) / 2, (by0 + by1) / 2)
    pb = ek(zx if zx else (bx0 + bx1) / 2, zy if zy else (by0 + by1) / 2)
    def yol(t):
        if t < 0.8:
            return p0
        if t < 2.5:
            e = ease((t - 0.8) / 1.7)
            return (lerp(p0[0], pa[0], e), lerp(p0[1], pa[1], e))
        if t < 3.6:
            return pa
        if t < 4.8:
            e = ease((t - 3.6) / 1.2)
            return (lerp(pa[0], pb[0], e), lerp(pa[1], pb[1], e))
        return pb
    ix, iy = yol(tl)
    ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    for tk in (t_k1, t_k2):
        if tk <= tl < tk + 0.45:
            r = 14 + 60 * ((tl - tk) / 0.45)
            rd.ellipse([ix - r, iy - r, ix + r, iy + r], outline=(214, 172, 72, int(230 * (1 - (tl - tk) / 0.45))), width=6)
    bas = 1.25 if min(abs(tl - t_k1), abs(tl - t_k2)) > 0.1 else 1.1
    _imlec(rd, ix, iy, bas)
    fr.alpha_composite(ring)
    return fr.convert("RGB")


def kanal_sfx(sh, bas):
    return [(bas + 2.6, "fare", 0.9), (bas + 2.75, "pop", 0.6), (bas + 4.9, "fare", 0.9), (bas + 5.0, "zil", 0.9)]


# ------------------------------------------------------------------ SERBEST STOK KLIP (Pixabay, gevsek suzgec)
_KULL = set()


def klip_serbest(sorgular, kullanilan):
    import robot as R
    anahtar = R.pixabay_anahtari()
    if not anahtar:
        return None
    onb = os.path.join(R.GECICI_KLASOR, "pixabay")
    os.makedirs(onb, exist_ok=True)
    yasak = {"kid", "kids", "child", "children", "baby", "toddler", "girl", "boy", "nude", "naked", "sexy", "bikini"}
    for q in sorgular:
        try:
            hl = R._pixabay_ara("video", q, anahtar)
        except Exception:
            hl = []
        hl = [h for h in hl if h["id"] not in kullanilan and h["id"] not in _KULL
              and not ({t.strip() for t in h.get("tags", "").lower().replace(",", " ").split()} & yasak)]
        kw = [w for w in q.lower().split() if len(w) >= 4]
        def skor(h):
            tg = h.get("tags", "").lower()
            return sum(1 for w in kw if w in tg or w.rstrip("s") in tg)
        hl = [h for h in hl if skor(h) >= max(1, min(2, len(kw)))]
        hl.sort(key=lambda h: (-skor(h), -(h.get("downloads", 0) + 20 * h.get("likes", 0))))
        for h in hl[:5]:
            v = None
            for boy in ("large", "medium", "small"):
                c = (h.get("videos") or {}).get(boy) or {}
                if c.get("url") and 0 < c.get("size", 0) < 45_000_000:
                    v = c
                    break
            if not v:
                continue
            yol = os.path.join(onb, f"{h['id']}.mp4")
            try:
                if not R._indir(v["url"], yol):
                    continue
                pk = R.video_parlakligi(yol)
                if pk is not None and pk < 22:
                    continue
                kullanilan.add(h["id"])
                _KULL.add(h["id"])
                print(f"   serbest klip: {q!r} -> {h['id']} | {h.get('tags','')[:80]}", flush=True)
                return yol
            except Exception:
                continue
    return None
