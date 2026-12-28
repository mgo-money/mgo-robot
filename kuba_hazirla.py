"""Kuba Short'u hazirlik: sahne tabanlari (mp4), kartlar, grafikler. Ciktilar ozel/kuba/ altina; kutular kuba/kutular.json."""
import os
import json
import subprocess
import math
from PIL import Image, ImageDraw, ImageFilter
import efektler as E
import kuba_ortak as O

K = O.K
G, Y = O.G, O.Y
OZ = os.path.join(K, "ozel", "kuba")
os.makedirs(OZ, exist_ok=True)
KUTULAR = {}


def kaydet_png(im, ad):
    yol = os.path.join(OZ, ad + ".png")
    im.convert("RGB").save(yol)
    return yol


def statik_mp4(png, mp4, sure=40):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", png, "-t", str(sure), "-r", "30",
                    "-vf", "eq=brightness=0.10:saturation=1.18:contrast=1.04", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", mp4], check=True)


def katman_kaydet(im, ad):
    im.save(os.path.join(OZ, ad + ".png"))


# ---------------------------------------------------------------- 1) bombalama klibi (cerceveli, bayrakli)
def klip_sahnesi(kaynak):
    cw, chh = 1010, 919          # 860x782 -> 1010 genislik
    x0, y0 = (G - cw) // 2, 470
    deko = Image.new("RGBA", (G, Y), (0, 0, 0, 0))
    d = ImageDraw.Draw(deko)
    pad = 12
    d.rounded_rectangle((x0 - pad, y0 - pad, x0 + cw + pad, y0 + chh + pad), radius=10, outline=(244, 241, 232, 255), width=pad)
    # kose bayraklari
    a = O.bayrak_cip("abd", 150, 100)
    k = O.bayrak_cip("kuba", 150, 100)
    deko.alpha_composite(a, (x0 - 28, y0 - 76))
    deko.alpha_composite(k, (x0 + cw - a.width + 28, y0 - 76))
    decopng = os.path.join(OZ, "s1_deko.png")
    deko.save(decopng)
    bg = f"[0:v]scale={G}:{Y}:force_original_aspect_ratio=increase,crop={G}:{Y},boxblur=36:4,eq=brightness=-0.30:saturation=0.8[bg]"
    fc = (f"{bg};[0:v]scale={cw}:{chh}[cl];[bg][cl]overlay={x0}:{y0}[a];[a][1:v]overlay=0:0,"
          "eq=brightness=0.10:saturation=1.18:contrast=1.04,format=yuv420p[v]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "3", "-i", kaynak, "-loop", "1", "-i", decopng, "-filter_complex", fc,
                    "-map", "[v]", "-an", "-t", "31", "-r", "30", "-c:v", "libx264", "-crf", "19", os.path.join(OZ, "s1.mp4")], check=True)


# ---------------------------------------------------------------- 2) harita tabani
def harita_sahnesi():
    b = O.harita_taban()
    p = kaydet_png(b, "harita_taban")
    statik_mp4(p, os.path.join(OZ, "harita.mp4"))


# ---------------------------------------------------------------- 3) Trump kartlari
def kart_taban(foto, kirp, ad, rol, baslik, metin, ad_kutu, foto_xy=(60, 330), foto_wh=(960, 600)):
    base = O.koyu_zemin()
    kart = O.foto_karti(os.path.join(OZ, foto), foto_wh, kirp)
    O.golgeli(base, kart, foto_xy)
    O.ad_etiketi(base, (foto_xy[0] + 24, foto_xy[1] + foto_wh[1] - 66), ad, rol)
    return base


def trump_kartlari():
    # --- sahne A: Trump 1 + vurus aciklamasi
    base = kart_taban("trump1.png", (0, 90, 747, 90 + int(747 * 600 / 960)), "DONALD TRUMP", "ABD Başkanı", "", "", None)
    d = ImageDraw.Draw(base)
    py0, py1 = 970, 1330
    d.rounded_rectangle((60, py0, 1020, py1), radius=30, fill=(12, 24, 52, 235), outline=(227, 179, 65, 255), width=4)
    d.rounded_rectangle((60, py0, 76, py1), radius=8, fill=(227, 179, 65, 255))
    d.text((106, py0 + 26), "TRUMP'IN AÇIKLAMASI", font=E.anton(34), fill=(227, 179, 65, 255))
    f = E.anton(50)
    kut, _ = O.yazi_blogu(d, 106, py0 + 82, "“Havana Limanı'ndaki *askeri tesis ve tersane* hedef alındı. Küba'nın saldırgan *İHA ve füze programı* yok edildi.”", f, 880, kontur=0)
    KUTULAR["trump_a"] = kut
    kaydet_png(base, "trump_a")
    statik_mp4(os.path.join(OZ, "trump_a.png"), os.path.join(OZ, "trump_a.mp4"))

    # --- sahne B: Trump 2 + yetkililer (taban) + uyari (katman)
    base = kart_taban("trump2.png", (0, 390, 747, 390 + int(747 * 600 / 960)), "DONALD TRUMP", "ABD Başkanı", "", "", None)
    d = ImageDraw.Draw(base)
    py0, py1 = 970, 1420
    d.rounded_rectangle((60, py0, 1020, py1), radius=30, fill=(12, 24, 52, 235), outline=(227, 179, 65, 255), width=4)
    d.rounded_rectangle((60, py0, 76, py1), radius=8, fill=(227, 179, 65, 255))
    d.text((106, py0 + 22), "ABD'Lİ YETKİLİLER (CBS)", font=E.anton(32), fill=(110, 170, 255, 255))
    f = E.anton(46)
    kut1, y1 = O.yazi_blogu(d, 106, py0 + 66, "“Operasyon *sınırlı*. Yeni saldırı planlanmıyor.”", f, 880)
    KUTULAR["trump_b1"] = kut1
    kaydet_png(base, "trump_b")
    statik_mp4(os.path.join(OZ, "trump_b.png"), os.path.join(OZ, "trump_b.mp4"))
    kat = Image.new("RGBA", (G, Y), (0, 0, 0, 0))
    dk = ImageDraw.Draw(kat)
    ys = y1 + 14
    dk.line((106, ys, 975, ys), fill=(70, 88, 130, 255), width=3)
    dk.text((106, ys + 18), "TRUMP'IN UYARISI", font=E.anton(32), fill=(255, 120, 100, 255))
    kut2, _ = O.yazi_blogu(dk, 106, ys + 62, "“Küba saldırgan bir hamle yaparsa *çok daha güçlü ve sert bir saldırı* gelecek.”", f, 880)
    KUTULAR["trump_b2"] = kut2
    katman_kaydet(kat, "trump_b_uyari")


# ---------------------------------------------------------------- 4) Hurmuz tabanlari
def hurmuz_sahneleri():
    base = O.koyu_zemin()
    im = Image.open(os.path.join(OZ, "hurmuz.png")).convert("RGB").resize((1080, 1080), Image.LANCZOS)
    # kose gecisini yumusat: kenarlara hafif karartma
    base.alpha_composite(im.convert("RGBA"), (0, 340))
    d = ImageDraw.Draw(base)
    d.rectangle((0, 340, 1079, 342), fill=(227, 179, 65, 255))
    d.rectangle((0, 1418, 1079, 1420), fill=(227, 179, 65, 255))
    p = kaydet_png(base, "hurmuz_taban")
    statik_mp4(p, os.path.join(OZ, "hurmuz.mp4"))
    # TRT gemi haritasi (logo kirpilmis)
    base = O.koyu_zemin()
    tr = Image.open(os.path.join(OZ, "hurmuz_trt_temiz.png")).convert("RGB")
    w = 1080
    h = int(tr.height * w / tr.width)
    tr = tr.resize((w, h), Image.LANCZOS)
    y0 = 520
    base.alpha_composite(tr.convert("RGBA"), (0, y0))
    d = ImageDraw.Draw(base)
    d.rectangle((0, y0 - 3, 1079, y0), fill=(227, 179, 65, 255))
    d.rectangle((0, y0 + h, 1079, y0 + h + 3), fill=(227, 179, 65, 255))
    p = kaydet_png(base, "gemiler_taban")
    statik_mp4(p, os.path.join(OZ, "gemiler.mp4"))
    return y0, h


# ---------------------------------------------------------------- 5) grafikler
SSG = 2


class Grafik:
    def __init__(self, ad, baslik, alt, ust=(150, 600), alt_sag=(1010, 1250)):
        self.ad = ad
        self.px0, self.py0 = ust
        self.px1, self.py1 = alt_sag
        self.baslik, self.alt = baslik, alt
        self.W, self.H = G * SSG, Y * SSG

    def _tuval(self):
        im = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        return im, ImageDraw.Draw(im)

    def S(self, v):
        return int(round(v * SSG))

    def kucult(self, im):
        return im.resize((G, Y), Image.LANCZOS)

    def xy(self, xv, yv):
        """xv: 0..1 oran, yv: veri degeri -> (px, py)."""
        px = self.px0 + (self.px1 - self.px0) * xv
        py = self.py1 - (self.py1 - self.py0) * (yv - self.ymin) / (self.ymax - self.ymin)
        return px, py

    def taban(self, ymin, ymax, yetiketler, xetiketler, bicim):
        self.ymin, self.ymax = ymin, ymax
        base = O.koyu_zemin().resize((self.W, self.H), Image.BILINEAR)
        im, d = self._tuval()
        S = self.S
        # panel
        d.rounded_rectangle((S(40), S(500), S(1040), S(1330)), radius=S(30), fill=(10, 20, 44, 215), outline=(70, 88, 130, 255), width=S(3))
        d.text((S(70), S(530)), self.baslik, font=E.anton(S(62)), fill=E.ALTIN + (255,))
        d.text((S(72), S(618)), self.alt, font=E.anton(S(28)), fill=(150, 160, 175, 255))
        self.py0 = 690
        for v in yetiketler:
            _, py = self.xy(0, v)
            d.line((S(self.px0), S(py), S(self.px1), S(py)), fill=(90, 110, 150, 70), width=S(2))
            d.text((S(self.px0 - 12), S(py)), bicim(v), font=E.anton(S(30)), fill=(170, 182, 200, 255), anchor="rm")
        for xv, et in xetiketler:
            px, _ = self.xy(xv, ymin)
            d.line((S(px), S(self.py0), S(px), S(self.py1)), fill=(90, 110, 150, 40), width=S(2))
            d.text((S(px), S(self.py1 + 34)), et, font=E.anton(S(28)), fill=(170, 182, 200, 255), anchor="mm")
        base.alpha_composite(im)
        return self.kucult(base).convert("RGB")


def _etiket(d, S, xy, metin, renk, boyut=34, zemin=None, anchor="mm", kontur=5):
    f = E.anton(S(boyut))
    if zemin:
        w = d.textlength(metin, font=f)
        x, y = S(xy[0]), S(xy[1])
        pad = S(16)
        ax = x - w / 2 if anchor[0] == "m" else (x if anchor[0] == "l" else x - w)
        d.rounded_rectangle((ax - pad, y - S(boyut * 0.75), ax + w + pad, y + S(boyut * 0.75)), radius=S(14), fill=zemin + (255,), outline=(255, 255, 255, 255), width=S(3))
        d.text((x, y), metin, font=f, fill=(255, 255, 255, 255), anchor=anchor)
    else:
        d.text((S(xy[0]), S(xy[1])), metin, font=f, fill=renk + (255,), anchor=anchor, stroke_width=S(kontur), stroke_fill=(5, 10, 24, 255))


def veri_15dk():
    v = json.load(open(os.path.join(K, "kuba", "veri.json"), encoding="utf-8"))
    out = {}
    for ad in ("altin", "dxy"):
        seri = [p for t, p in v[ad + "_15dk"] if t >= "2026-12-27 18:00"]
        out[ad] = seri
    out["ohlc"] = v["altin_ohlc"]
    return out


def grafik_gunluk(ad, seri, baslik, alt, ymin, ymax, ytick, bicim, etiketler):
    g = Grafik(ad, baslik, alt)
    n = len(seri)
    xet = [(i / (n - 1), f"{(2 + i // 4) % 24:02d}:00") for i in range(0, n, 8)]
    taban = g.taban(ymin, ymax, ytick, xet, bicim)
    kaydet_png(taban, ad + "_taban")
    statik_mp4(os.path.join(OZ, ad + "_taban.png"), os.path.join(OZ, ad + ".mp4"))
    S = g.S
    # cizgi katmani
    im, d = g._tuval()
    pts = [g.xy(i / (n - 1), p) for i, p in enumerate(seri)]
    dolgu = Image.new("RGBA", im.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(dolgu)
    dd.polygon([(S(pts[0][0]), S(g.py1))] + [(S(x), S(y)) for x, y in pts] + [(S(pts[-1][0]), S(g.py1))], fill=(255, 205, 64, 40))
    im.alpha_composite(dolgu)
    d = ImageDraw.Draw(im)
    gl = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(gl).line([(S(x), S(y)) for x, y in pts], fill=(255, 200, 60, 150), width=S(16), joint="curve")
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(S(6))))
    d = ImageDraw.Draw(im)
    d.line([(S(x), S(y)) for x, y in pts], fill=(255, 214, 90, 255), width=S(8), joint="curve")
    katman_kaydet(g.kucult(im), ad + "_cizgi")
    return g, pts


def grafik_altin(h):
    seri = h["altin"]
    g, pts = grafik_gunluk("g_altin", seri, "ALTIN (ONS) · BUGÜN", "Pazartesi, Türkiye saati · 15 dakikalık", 3590, 3668, [3600, 3620, 3640, 3660], lambda v: f"{int(v):,}".replace(",", "."), None)
    S = g.S
    n = len(seri)
    ok_i = 32
    # saldiri cizgisi
    im, d = g._tuval()
    px, _ = g.xy(ok_i / (n - 1), seri[ok_i])
    for yy in range(int(g.py0), int(g.py1), 22):
        d.line((S(px), S(yy), S(px), S(yy + 12)), fill=(226, 72, 61, 255), width=S(5))
    _etiket(d, S, (px, g.py0 - 38), "SALDIRI AÇIKLANDI", O.KIRMIZI, boyut=30, zemin=(176, 30, 40))
    katman_kaydet(g.kucult(im), "g_altin_saldiri")
    # zirve -> dip
    zi = max(range(n), key=lambda i: seri[i] if i < ok_i + 1 else -1)
    di = min(range(ok_i, n), key=lambda i: seri[i])
    im, d = g._tuval()
    zx, zy = g.xy(zi / (n - 1), seri[zi])
    dx, dy = g.xy(di / (n - 1), seri[di])
    d.ellipse((S(zx - 13), S(zy - 13), S(zx + 13), S(zy + 13)), fill=(64, 201, 120, 255), outline=(255, 255, 255, 255), width=S(4))
    d.ellipse((S(dx - 13), S(dy - 13), S(dx + 13), S(dy + 13)), fill=(226, 72, 61, 255), outline=(255, 255, 255, 255), width=S(4))
    bin_ = lambda v: f"{v:,.0f}".replace(",", ".")
    _etiket(d, S, (zx + 20, zy - 46), f"ZİRVE {bin_(seri[zi])} $", (64, 201, 120), boyut=34, anchor="lm")
    _etiket(d, S, (dx + 6, dy + 56), f"DİP {bin_(seri[di])} $", (226, 72, 61), boyut=34, anchor="mm")
    oran = (seri[di] / seri[zi] - 1) * 100
    d.line((S(zx + 90), S(zy + 40), S(dx - 40), S(dy - 36)), fill=(226, 72, 61, 255), width=S(8))
    katman_kaydet(g.kucult(im), "g_altin_notlar")
    # buyuk yuzde damgasi
    im, d = g._tuval()
    d.rounded_rectangle((S(560), S(730), S(1010), S(870)), radius=S(26), fill=(176, 30, 40, 245), outline=(255, 255, 255, 255), width=S(4))
    d.text((S(785), S(800)), "−%" + f"{abs(oran):.1f}".replace(".", ","), font=E.anton(S(104)), fill=(255, 255, 255, 255), anchor="mm")
    katman_kaydet(g.kucult(im), "g_altin_damga")
    return {"oran": oran, "zirve": seri[zi], "dip": seri[di], "son": seri[-1], "ok_i": ok_i}


def grafik_dolar(h):
    seri = h["dxy"]
    g, pts = grafik_gunluk("g_dolar", seri, "DOLAR ENDEKSİ · BUGÜN", "Pazartesi, Türkiye saati · 15 dakikalık", 106.05, 106.52, [106.1, 106.2, 106.3, 106.4, 106.5], lambda v: f"{v:.1f}".replace(".", ","), None)
    S = g.S
    n = len(seri)
    ok_i = 32
    im, d = g._tuval()
    px, _ = g.xy(ok_i / (n - 1), seri[ok_i])
    for yy in range(int(g.py0), int(g.py1), 22):
        d.line((S(px), S(yy), S(px), S(yy + 12)), fill=(226, 72, 61, 255), width=S(5))
    _etiket(d, S, (px, g.py0 - 38), "SALDIRI AÇIKLANDI", O.KIRMIZI, boyut=30, zemin=(176, 30, 40))
    katman_kaydet(g.kucult(im), "g_dolar_saldiri")
    ilk = seri[0]
    zi = max(range(n), key=lambda i: seri[i])
    im, d = g._tuval()
    ax, ay = g.xy(0, seri[0])
    zx, zy = g.xy(zi / (n - 1), seri[zi])
    d.ellipse((S(zx - 13), S(zy - 13), S(zx + 13), S(zy + 13)), fill=(64, 201, 120, 255), outline=(255, 255, 255, 255), width=S(4))
    _etiket(d, S, (zx - 20, zy - 46), f"{seri[zi]:.2f}".replace(".", ","), (64, 201, 120), boyut=36, anchor="rm")
    d.line((S(ax + 20), S(ay + 60), S(zx - 40), S(zy + 40)), fill=(64, 201, 120, 255), width=S(8))
    katman_kaydet(g.kucult(im), "g_dolar_notlar")
    oran = (seri[zi] / seri[0] - 1) * 100
    im, d = g._tuval()
    d.rounded_rectangle((S(110), S(730), S(560), S(870)), radius=S(26), fill=(24, 130, 74, 245), outline=(255, 255, 255, 255), width=S(4))
    d.text((S(335), S(800)), "+%" + f"{oran:.1f}".replace(".", ","), font=E.anton(S(104)), fill=(255, 255, 255, 255), anchor="mm")
    katman_kaydet(g.kucult(im), "g_dolar_damga")
    return {"oran": oran, "zirve": seri[zi], "ilk": seri[0]}


def grafik_mart(h):
    o = [r for r in h["ohlc"] if "2026-02-23" <= r[0] <= "2026-03-11"]
    n = len(o)
    g = Grafik("g_mart", "İRAN SALDIRISINDA ALTIN", "Günlük mumlar · ons altın · ABD doları", ust=(150, 690))
    ymin, ymax = 4950, 5480
    taban = g.taban(ymin, ymax, [5000, 5100, 5200, 5300, 5400], [((i + 0.5) / n, o[i][0][8:10] + "." + o[i][0][5:7]) for i in range(0, n, 3)], lambda v: f"{int(v):,}".replace(",", "."))
    kaydet_png(taban, "g_mart_taban")
    statik_mp4(os.path.join(OZ, "g_mart_taban.png"), os.path.join(OZ, "g_mart.mp4"))
    S = g.S
    im, d = g._tuval()
    gw = (g.px1 - g.px0) / n
    for i, (t, a, yu, dd_, c) in enumerate(o):
        x = g.px0 + gw * (i + 0.5)
        renk = (64, 201, 120) if c >= a else (226, 72, 61)
        _, yy_hi = g.xy(0, yu)
        _, yy_lo = g.xy(0, dd_)
        _, ya = g.xy(0, a)
        _, yc = g.xy(0, c)
        d.line((S(x), S(yy_hi), S(x), S(yy_lo)), fill=renk + (255,), width=S(5))
        d.rectangle((S(x - gw * 0.30), S(min(ya, yc)), S(x + gw * 0.30), S(max(ya, yc) + 2)), fill=renk + (255,))
    katman_kaydet(g.kucult(im), "g_mart_mumlar")
    # saldiri notlari: 2 Mart mumu
    k = next(i for i, r in enumerate(o) if r[0] == "2026-03-02")
    x = g.px0 + gw * (k + 0.5)
    _, yh = g.xy(0, o[k][2])
    _, yc = g.xy(0, o[k][4])
    k2 = next(i for i, r in enumerate(o) if r[0] == "2026-03-03")
    x2 = g.px0 + gw * (k2 + 0.5)
    _, yc2 = g.xy(0, o[k2][4])
    im, d = g._tuval()
    d.ellipse((S(x - 18), S(yh - 18), S(x + 18), S(yh + 18)), outline=(255, 224, 0, 255), width=S(6))
    bin_ = lambda v: f"{v:,.0f}".replace(",", ".")
    _etiket(d, S, (x - 30, yh - 52), f"İLK TEPKİ: {bin_(o[k][2])} $", (255, 224, 0), boyut=34, anchor="rm")
    katman_kaydet(g.kucult(im), "g_mart_zirve")
    im, d = g._tuval()
    d.ellipse((S(x2 - 18), S(yc2 - 18), S(x2 + 18), S(yc2 + 18)), outline=(226, 72, 61, 255), width=S(6))
    _etiket(d, S, (x2 + 20, yc2 + 70), f"SONRA: {bin_(o[k2][4])} $", (226, 72, 61), boyut=34, anchor="lm")
    d.line((S(x + 16), S(yh + 30), S(x2 - 8), S(yc2 - 30)), fill=(226, 72, 61, 255), width=S(8))
    katman_kaydet(g.kucult(im), "g_mart_dusus")
    im, d = g._tuval()
    _etiket(d, S, (540, 1230), "ABD + İSRAİL İRAN'I VURDU", O.KIRMIZI, boyut=34, zemin=(176, 30, 40))
    katman_kaydet(g.kucult(im), "g_mart_baslik")
    return {"zirve": o[k][2], "sonra": o[k2][4]}


if __name__ == "__main__":
    import sys
    adimlar = sys.argv[1:] or ["klip", "harita", "trump", "hurmuz", "grafik"]
    if "klip" in adimlar:
        klip_sahnesi("/mnt/user-data/uploads/1aa5764a-ScreenRecording_12-28-2026_12-07-14_1.mov")
    if "harita" in adimlar:
        harita_sahnesi()
    if "trump" in adimlar:
        trump_kartlari()
    if "hurmuz" in adimlar:
        y0, h = hurmuz_sahneleri()
        KUTULAR["gemiler"] = [y0, h]
    if "grafik" in adimlar:
        v = veri_15dk()
        KUTULAR["altin"] = grafik_altin(v)
        KUTULAR["dolar"] = grafik_dolar(v)
        KUTULAR["mart"] = grafik_mart(v)
    yol = os.path.join(K, "kuba", "kutular.json")
    eski = json.load(open(yol)) if os.path.exists(yol) else {}
    eski.update(KUTULAR)
    json.dump(eski, open(yol, "w"), ensure_ascii=False, indent=1)
    print(json.dumps(KUTULAR, ensure_ascii=False)[:1500])
