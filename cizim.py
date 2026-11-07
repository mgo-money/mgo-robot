"""Cizim animasyon motoru (TEST): kodla cizilen sade vektor sahneler. Telifsiz, internet/kredi gerektirmez.
Her sahne: sahne_xxx(t) -> RGBA dikey kare (1080x1920). Kullanim: python cizim.py [onizleme|video] [cikti_yolu]
Kalite: 2x ic cozunurluk + kucultme (kenar yumusatma), yumusak hareket egrileri, kamera + sarsinti."""
import math
import os
import random
import subprocess
import sys

from PIL import Image, ImageDraw

import efektler as E

G, Y = 1080, 1920
FPS = 30
S = 2                       # ic cozunurluk carpani
SW, SH = 1080, 1240         # sahne alani (mantiksal)
ST = 330                    # sahne alaninin tam karedeki ust konumu
ZEMIN = (11, 22, 18)
IZGARA = (19, 33, 27)
ALTIN = E.ALTIN
KOYU_ALTIN = (196, 150, 46)
DUVAR = (232, 226, 210)
SUTUN = (248, 244, 232)
BASAMAK = (206, 200, 184)
KIRMIZI = E.KIRMIZI
YAZI = E.YAZI
sinir, yumusak, cikis, geri = E.sinir, E.yumusak, E.cikis_ease, E.geri

ZEMIN_Y = 900               # yer cizgisi (mantiksal)


class Sahne:
    """Mantiksal koordinatlarla ciz; kamera (zoom) ve nesne donusumu (xf) burada uygulanir."""

    def __init__(s, zoom=1.0):
        s.im = Image.new("RGBA", (SW * S, SH * S), (0, 0, 0, 0))
        s.d = ImageDraw.Draw(s.im)
        s.z = zoom
        s.xf = None  # (ox, oy, olcek, dx, dy)

    def P(s, x, y):
        if s.xf:
            ox, oy, sc, dx, dy = s.xf
            x = ox + (x - ox) * sc + dx
            y = oy + (y - oy) * sc + dy
        return ((x - 540) * s.z + 540) * S, ((y - 700) * s.z + 620) * S

    def L(s, v):
        return v * s.z * S * (s.xf[2] if s.xf else 1.0)

    def elips(s, cx, cy, rx, ry, f):
        x, y = s.P(cx, cy)
        rx, ry = s.L(rx), s.L(ry)
        s.d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=f)

    def rect(s, x0, y0, x1, y1, f, r=0):
        a, b = s.P(x0, y0), s.P(x1, y1)
        if r:
            s.d.rounded_rectangle([a, b], radius=s.L(r), fill=f)
        else:
            s.d.rectangle([a, b], fill=f)

    def poly(s, pts, f):
        s.d.polygon([s.P(*p) for p in pts], fill=f)

    def cizgi(s, p, q, w, f):
        a, b = s.P(*p), s.P(*q)
        ww = max(1, int(s.L(w)))
        s.d.line([a, b], fill=f, width=ww)
        r = ww / 2
        for c in (a, b):
            s.d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=f)

    def yazi(s, xy, metin, boyut, f, anton=False):
        x, y = s.P(*xy)
        px = max(8, int(boyut * s.z * S * (s.xf[2] if s.xf else 1.0)))
        font = E.anton(px) if anton else E.kalin(px)
        s.d.text((x, y), metin, font=font, fill=f, anchor="mm")


# ---------------------------------------------------------------- nesneler

def banka(s, t, kasa, kapali_t):
    """Banka binasi. t: sahne zamani. Acilista 'pop', panikte sarsilir, en sonda kepenk kapanir."""
    gy = ZEMIN_Y
    pop = geri(sinir((t - 0.05) / 0.7))
    if pop <= 0.01:
        return
    sar = 7 * yumusak((t - 4.4) / 1.6) * (1 - yumusak((t - 7.0) / 0.3))
    dx, dy = sar * math.sin(t * 61), sar * 0.6 * math.cos(t * 47)
    s.xf = (540, gy, 0.6 + 0.4 * pop, dx, dy)
    # golge
    s.elips(540, gy + 4, 380, 26, (6, 12, 10, 170))
    # basamaklar
    s.rect(200, gy - 28, 880, gy, BASAMAK, 6)
    s.rect(235, gy - 58, 845, gy - 26, (220, 214, 198), 6)
    # ana duvar
    s.rect(272, gy - 402, 808, gy - 56, DUVAR)
    # korniş + alınlık
    s.rect(236, gy - 420, 844, gy - 394, KOYU_ALTIN, 6)
    s.poly([(236, gy - 420), (540, gy - 585), (844, gy - 420)], ALTIN)
    s.poly([(310, gy - 432), (540, gy - 548), (770, gy - 432)], KOYU_ALTIN)
    s.elips(540, gy - 468, 36, 36, (14, 28, 22))
    s.yazi((540, gy - 466), "$", 46, ALTIN)
    # sutunlar
    for cx in (330, 440, 640, 750):
        s.rect(cx - 24, gy - 394, cx + 24, gy - 62, SUTUN, 4)
        s.rect(cx - 30, gy - 394, cx + 30, gy - 376, (214, 208, 192), 4)
        s.rect(cx - 30, gy - 78, cx + 30, gy - 60, (214, 208, 192), 4)
        s.rect(cx - 8, gy - 360, cx - 2, gy - 96, (226, 220, 204))
    # kapi
    s.rect(486, gy - 270, 594, gy - 58, (34, 28, 24), 10)
    isik = 1 - 0.55 * yumusak((t - 6.0) / 1.0)
    s.rect(494, gy - 262, 586, gy - 58, (int(150 * isik) + 40, int(104 * isik) + 30, int(48 * isik) + 20), 8)
    if kapali_t > 0:   # kepenk asagi iner
        h = 204 * yumusak(kapali_t / 0.7)
        s.rect(494, gy - 262, 586, gy - 262 + h, (120, 124, 130), 4)
        for k in range(0, int(h), 22):
            s.rect(494, gy - 262 + k, 586, gy - 258 + k, (84, 88, 94))
    # kirmizi uyari (kasa bosalirken)
    p = sinir((t - 6.2) / 0.3) * (1 - sinir((t - 7.4) / 0.9))
    if p > 0:
        k = Image.new("RGBA", s.im.size, (0, 0, 0, 0))
        kd = ImageDraw.Draw(k)
        a = [s.P(272, gy - 402), s.P(808, gy - 56)]
        kd.rectangle(a, fill=(226, 60, 50, int(110 * p * (0.6 + 0.4 * math.sin(t * 22)))))
        s.im.alpha_composite(k)
        s.d = ImageDraw.Draw(s.im)
    s.xf = None
    # KAPALI tabelasi
    if t > 7.0:
        tabela(s, t - 7.0, gy)


def tabela(s, u, gy):
    dusus = (1 - geri(sinir(u / 0.55))) * -320
    ac = 0.2 * math.exp(-max(0, u - 0.5) * 1.5) * math.sin(11 * max(0, u - 0.5))
    ox, oy = 540, gy - 262 + dusus
    w, h = 220, 82
    bw, bh = int(w * S * s.z), int(h * S * s.z)
    lay = Image.new("RGBA", (bw + 40, bh + 40), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle([20, 20, 20 + bw, 20 + bh], radius=int(14 * S * s.z), fill=(222, 58, 48))
    ld.rounded_rectangle([20 + 8 * S, 20 + 8 * S, 20 + bw - 8 * S, 20 + bh - 8 * S], radius=int(9 * S * s.z),
                         outline=(255, 236, 230), width=max(2, int(3 * S * s.z)))
    ld.text((20 + bw / 2, 20 + bh / 2), "KAPALI", font=E.anton(int(46 * S * s.z)), fill=(255, 250, 244), anchor="mm")
    lay = lay.rotate(math.degrees(ac), resample=Image.BICUBIC, expand=True, center=(lay.width / 2, 20))
    cx, cy = s.P(ox, oy + h / 2 + 24)
    # ipler
    p1, p2 = s.P(ox - 70, gy - 270), s.P(ox + 70, gy - 270)
    s.d.line([p1, (cx - 70 * S * s.z, cy - bh / 2)], fill=(210, 205, 190), width=int(4 * S * s.z))
    s.d.line([p2, (cx + 70 * S * s.z, cy - bh / 2)], fill=(210, 205, 190), width=int(4 * S * s.z))
    s.im.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))
    s.d = ImageDraw.Draw(s.im)


def kasa_cubugu(s, t, oran):
    y = 1010
    s.elips(230, y + 16, 28, 28, (34, 52, 46))
    s.elips(230, y + 16, 19, 19, ALTIN)
    s.elips(230, y + 16, 7, 7, (14, 28, 22))
    s.cizgi((230, y + 16), (240, y + 6), 4, (14, 28, 22))
    s.rect(280, y, 820, y + 32, (30, 46, 40), 16)
    if oran > 0.015:
        renk = ALTIN if oran > 0.28 else KIRMIZI
        s.rect(280, y, 280 + 540 * oran, y + 32, renk, 16)
    if t > 6.4 and oran <= 0.015:
        a = int(255 * (0.5 + 0.5 * math.sin(t * 14)))
        s.rect(280, y, 820, y + 32, (226, 60, 50, 0), 16)
        s.d.rounded_rectangle([s.P(280, y), s.P(820, y + 32)], radius=s.L(16), outline=(226, 60, 50, a), width=int(4 * S))


GOMLEK = [(226, 72, 61), (96, 140, 230), (64, 201, 120), (255, 170, 40), (180, 120, 220), (244, 241, 232), (70, 190, 200)]
ten_ler = [(246, 205, 170), (224, 172, 130), (176, 120, 84), (120, 80, 56)]


class Kisi:
    def __init__(k, i, rnd):
        k.i = i
        k.sol = i % 2 == 0
        k.renk = GOMLEK[rnd.randrange(len(GOMLEK))]
        k.ten = ten_ler[rnd.randrange(len(ten_ler))]
        k.hx = 300 + (i // 2) * 62 + rnd.uniform(-16, 16)
        k.hx = k.hx if k.sol else 1080 - k.hx
        k.hx = min(max(k.hx, 215), 865)
        k.derinlik = rnd.uniform(0, 1)
        k.y = ZEMIN_Y + 6 + k.derinlik * 76
        k.bas = -90 if k.sol else 1170
        k.t0 = 1.0 + i * 0.11
        k.sure = 1.5 + rnd.uniform(0, 0.4)


def kisi_ciz(s, k, t):
    ilerle = cikis((t - k.t0) / k.sure)
    x = k.bas + (k.hx - k.bas) * ilerle
    yuruyor = 0 < (t - k.t0) < k.sure * 0.92
    kor = yumusak((t - 3.0 - k.i * 0.05) / 0.9) * (1 - yumusak((t - 7.1) / 0.9))
    uzgun = yumusak((t - 7.2) / 1.1)
    faz = t * 11 + k.i * 1.7
    sc = 0.92 + 0.22 * k.derinlik
    y = k.y
    cokus = 10 * uzgun
    z = math.sin(faz) * 11 * (1 if yuruyor else 0.12)
    ziplama = abs(math.sin(faz)) * 7 * (1 if yuruyor else 0) + kor * abs(math.sin(t * 9 + k.i)) * 6
    by = y - ziplama
    s.elips(x, y + 4, 40 * sc, 9 * sc, (6, 12, 10, 150))
    # bacaklar
    bacak = (50, 58, 78)
    s.cizgi((x - 10 * sc, by - 62 * sc), (x - 10 * sc + z * sc, by - 4 * sc), 13 * sc, bacak)
    s.cizgi((x + 10 * sc, by - 62 * sc), (x + 10 * sc - z * sc, by - 4 * sc), 13 * sc, bacak)
    top = by - 148 * sc + cokus * sc
    # govde
    s.rect(x - 25 * sc, top + 34 * sc, x + 25 * sc, by - 56 * sc, k.renk, int(12 * sc))
    # kollar
    omuz_y = top + 46 * sc
    for yon in (-1, 1):
        if kor > 0.05:
            el = (x + yon * (30 + 12 * kor) * sc, omuz_y - (46 + 10 * math.sin(t * 13 + k.i + yon)) * kor * sc)
        else:
            el = (x + yon * 30 * sc, omuz_y + (36 - uzgun * 4) * sc + z * 0.7 * yon * sc * (1 if yuruyor else 0))
        s.cizgi((x + yon * 22 * sc, omuz_y), el, 11 * sc, k.renk)
        s.elips(el[0], el[1], 7 * sc, 7 * sc, k.ten)
    # bas
    s.elips(x, top + 16 * sc + 4 * uzgun * sc, 24 * sc, 25 * sc, k.ten)
    # gozler / agiz
    gy_ = top + 14 * sc + 4 * uzgun * sc
    s.elips(x - 8 * sc, gy_, 3 * sc, 3.4 * sc, (30, 24, 22))
    s.elips(x + 8 * sc, gy_, 3 * sc, 3.4 * sc, (30, 24, 22))
    if kor > 0.4:
        s.elips(x, gy_ + 12 * sc, 6 * sc, 7 * sc, (60, 20, 20))
    elif uzgun > 0.4:
        s.cizgi((x - 7 * sc, gy_ + 14 * sc), (x + 7 * sc, gy_ + 14 * sc), 3 * sc, (60, 40, 36))
    else:
        s.cizgi((x - 7 * sc, gy_ + 11 * sc), (x + 7 * sc, gy_ + 11 * sc), 3 * sc, (60, 40, 36))
    # unlem balonu
    if k.i % 3 == 0 and kor > 0.3:
        b = geri(sinir((kor - 0.3) / 0.5))
        r = 19 * b * sc
        s.elips(x + 18 * sc, top - 22 * sc, r, r, KIRMIZI)
        if b > 0.6:
            s.yazi((x + 18 * sc, top - 21 * sc), "!", 26 * b * sc, (255, 250, 244), anton=True)


class Para:
    def __init__(p, rnd):
        p.ts = rnd.uniform(3.2, 6.6)
        p.vx = rnd.uniform(-430, 430)
        p.vy = rnd.uniform(-720, -420)
        p.tip = rnd.randrange(3)
        p.x0, p.y0 = 540, ZEMIN_Y - 130
        p.zemin = ZEMIN_Y + rnd.uniform(20, 70)


def para_ciz(s, p, t):
    dt = t - p.ts
    if dt < 0 or t > 8.4:
        return
    g = 1500.0
    # yere inis zamani
    disc = p.vy ** 2 + 2 * g * (p.zemin - p.y0)
    ti = (p.vy * -1 + math.sqrt(disc)) / g
    d = min(dt, ti)
    x = p.x0 + p.vx * d
    y = p.y0 + p.vy * d + 0.5 * g * d * d
    if dt > ti:          # kucuk ziplama
        z = dt - ti
        y -= abs(math.sin(z * 9)) * 14 * math.exp(-z * 3)
    a = 1 - yumusak((t - 7.6) / 0.8)
    if p.tip == 0:
        s.elips(x, y, 15, 15, ALTIN)
        s.elips(x, y, 9, 9, KOYU_ALTIN)
    elif p.tip == 1:
        ac = dt * 7
        w = 20 * abs(math.cos(ac)) + 4
        s.rect(x - w, y - 11, x + w, y + 11, (88, 196, 120), 4)
        s.rect(x - w * 0.5, y - 5, x + w * 0.5, y + 5, (60, 150, 90), 3)
    else:
        s.elips(x, y, 13, 13, (240, 200, 90))
        s.elips(x, y, 7, 7, (200, 150, 46))


def arka_plan():
    im = Image.new("RGBA", (G, Y), ZEMIN + (255,))
    d = ImageDraw.Draw(im)
    for x in range(0, G, 90):
        d.line([(x, 0), (x, Y)], fill=IZGARA, width=1)
    for yy in range(0, Y, 90):
        d.line([(0, yy), (G, yy)], fill=IZGARA, width=1)
    return im


_arka = None


def sahne_bankaya_hucum(t, baslik="BANKAYA HÜCUM"):
    global _arka
    if _arka is None:
        _arka = arka_plan()
    rnd = random.Random(11)
    kisiler = [Kisi(i, rnd) for i in range(16)]
    paralar = [Para(rnd) for _ in range(28)]
    zoom = 1.22 + 0.12 * yumusak((t - 2.5) / 4.0) - 0.12 * yumusak((t - 8.4) / 1.4)
    s = Sahne(zoom)
    kasa = 1 - yumusak((t - 2.2) / 4.3)
    # arkada hafif isik
    glow = Image.new("RGBA", (SW * S, SH * S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    cx, cy = 540 * S, 560 * S
    for r, a in ((520, 14), (420, 14), (320, 16)):
        gd.ellipse([cx - r * S, cy - r * S, cx + r * S, cy + r * S], fill=(227, 179, 65, a))
    s.im.alpha_composite(glow)
    s.d = ImageDraw.Draw(s.im)
    # yer
    s.rect(-200, ZEMIN_Y + 2, 1280, 1180, (15, 30, 24))
    s.rect(-200, ZEMIN_Y, 1280, ZEMIN_Y + 5, (30, 52, 42))
    banka(s, t, kasa, t - 7.0 if t > 7.0 else 0)
    for k in sorted(kisiler, key=lambda q: q.y):
        kisi_ciz(s, k, t)
    for p in paralar:
        para_ciz(s, p, t)
    kasa_cubugu(s, t, kasa)
    # kareye yerlestir
    kucuk = s.im.resize((SW, SH), Image.LANCZOS)
    # sahnenin alt kenari yumusakca solsun (sert cizgi olmasin)
    a = kucuk.getchannel("A")
    ma = Image.new("L", (SW, SH), 255)
    mp = ma.load()
    for yy in range(SH - 200, SH):
        v = int(255 * (SH - yy) / 200)
        for xx in range(0, SW, 1):
            mp[xx, yy] = v
    kucuk.putalpha(Image.fromarray(__import__("numpy").minimum(__import__("numpy").array(a), __import__("numpy").array(ma))))
    kare = _arka.copy()
    kare.alpha_composite(kucuk, (0, ST))
    d = ImageDraw.Draw(kare)
    # baslik
    b = geri(sinir((t - 0.5) / 0.5))
    if baslik and b > 0.01:
        f = E.anton(int(112 * (0.6 + 0.4 * b)))
        E.yazi(d, (G // 2, 190), baslik, f, ALTIN, kontur=0)
        d.rounded_rectangle([G // 2 - int(210 * b), 262, G // 2 + int(210 * b), 270], radius=4, fill=ALTIN)
    return kare


def video_yap(yol, sure=10.0, fn=sahne_bankaya_hucum):
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    p = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{G}x{Y}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                          "-pix_fmt", "yuv420p", yol], stdin=subprocess.PIPE)
    n = int(sure * FPS)
    for i in range(n):
        p.stdin.write(fn(i / FPS).convert("RGB").tobytes())
    p.stdin.close()
    p.wait()


if __name__ == "__main__":
    mod = sys.argv[1] if len(sys.argv) > 1 else "onizleme"
    cikti = sys.argv[2] if len(sys.argv) > 2 else "cizim_ornek"
    if mod == "onizleme":
        for t in (0.9, 2.2, 3.6, 5.2, 6.8, 8.6):
            sahne_bankaya_hucum(t).convert("RGB").save(f"{cikti}_{t:.1f}.png")
    else:
        video_yap(cikti if cikti.endswith(".mp4") else cikti + ".mp4")
