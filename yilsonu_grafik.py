"""Yil sonu Short'u: altin ve gumus 2026 yillik cizgi grafigi (dikey 1080x1920, animasyonlu)."""
import sys, json, math, subprocess, datetime as dt
sys.path.insert(0, ".")
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import numpy as np, imageio_ffmpeg
import efektler as E
FF = imageio_ffmpeg.get_ffmpeg_exe()
G, Y = 1080, 1920
SS = 2
PX0, PY0, PX1, PY1 = 90, 760, 1010, 1260        # cizim alani
d = json.load(open("gumus_ham.json"))

def seri(anahtar):
    s = sorted((a, b) for a, b in d[anahtar].items() if a >= "2026-01-01")
    return [(dt.date.fromisoformat(a), b) for a, b in s]

def zemin(foto, karart=0.45, bulanik=14):
    bg = Image.open(foto).convert("RGB")
    o = max(G / bg.width, Y / bg.height)
    bg = bg.resize((int(bg.width * o) + 1, int(bg.height * o) + 1), Image.LANCZOS)
    bg = bg.crop(((bg.width - G) // 2, (bg.height - Y) // 2, (bg.width - G) // 2 + G, (bg.height - Y) // 2 + Y)).filter(ImageFilter.GaussianBlur(bulanik))
    return Image.blend(bg, Image.new("RGB", (G, Y), (6, 10, 22)), karart)

def panel(taban, baslik, alt, renk):
    im = taban.convert("RGBA")
    ov = Image.new("RGBA", (G, Y), (0, 0, 0, 0)); dd = ImageDraw.Draw(ov)
    dd.rounded_rectangle((40, 520, 1040, 1380), radius=34, fill=(8, 16, 36, 210), outline=(80, 98, 140, 255), width=3)
    dd.text((74, 560), baslik, font=E.anton(78), fill=renk + (255,))
    dd.text((76, 660), alt, font=E.anton(32), fill=(160, 170, 188, 255))
    for i in range(5):
        yy = PY0 + (PY1 - PY0) * i / 4
        dd.line((PX0, yy, PX1, yy), fill=(90, 110, 150, 55), width=2)
    for ay, ad in zip(range(0, 12, 2), ["OCAK", "MART", "MAYIS", "TEMMUZ", "EYLÜL", "KASIM"]):
        xx = PX0 + (PX1 - PX0) * ay / 11.5
        dd.text((xx, PY1 + 40), ad, font=E.anton(28), fill=(160, 170, 188, 255), anchor="mm")
    im.alpha_composite(ov)
    return im

def uret(ad, anahtar, foto, baslik, alt, renk, ymin, ymax, sure=16.0, cizim_sn=6.5, fps=30):
    s = seri(anahtar); n = len(s)
    pts = []
    for i, (t, v) in enumerate(s):
        x = PX0 + (PX1 - PX0) * i / (n - 1)
        y = PY1 - (PY1 - PY0) * (v - ymin) / (ymax - ymin)
        pts.append((x, y))
    ip = max(range(n), key=lambda i: s[i][1])
    taban = panel(zemin(foto), baslik, alt, renk)
    p = subprocess.Popen([FF, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{G}x{Y}", "-r", str(fps), "-i", "-",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "20", f"ozel/yilsonu/{ad}.mp4"], stdin=subprocess.PIPE)
    W, H = (PX1 - PX0 + 160), (PY1 - PY0 + 160)
    for f in range(int(sure * fps)):
        t = f / fps
        u = E.yumusak(min(1.0, t / cizim_sn))
        k = max(2, int(u * (n - 1)) + 1)
        fr = taban.copy()
        ov = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); dd = ImageDraw.Draw(ov)
        ox, oy = PX0 - 80, PY0 - 80
        P = lambda q: ((q[0] - ox) * SS, (q[1] - oy) * SS)
        poly = [P(q) for q in pts[:k]]
        alan = poly + [(poly[-1][0], (PY1 - oy) * SS), (poly[0][0], (PY1 - oy) * SS)]
        dd.polygon(alan, fill=renk + (46,))
        dd.line(poly, fill=renk + (255,), width=10 * SS, joint="curve")
        r = 13 * SS
        dd.ellipse((poly[-1][0] - r, poly[-1][1] - r, poly[-1][0] + r, poly[-1][1] + r), fill=(255, 255, 255, 255))
        if k > ip:                                 # zirve isareti
            zx, zy = P(pts[ip]); g = E.geri((t - cizim_sn * 0.35) / 0.4) if False else min(1.0, max(0.0, (u * (n - 1) - ip) / 6))
            rr = (16 + 10 * g) * SS
            dd.ellipse((zx - rr, zy - rr, zx + rr, zy + rr), outline=(255, 255, 255, 255), width=5 * SS)
            dd.line((zx, zy + rr, zx, (PY1 - oy) * SS), fill=(255, 255, 255, 110), width=3 * SS)
        if t > cizim_sn:                           # bitis nabzi
            nb = ((t - cizim_sn) % 1.1) / 1.1
            rr = (14 + 44 * nb) * SS
            dd.ellipse((poly[-1][0] - rr, poly[-1][1] - rr, poly[-1][0] + rr, poly[-1][1] + rr), outline=(226, 72, 61, int(230 * (1 - nb))), width=5 * SS)
        ov = ov.resize((W, H), Image.LANCZOS)
        fr.alpha_composite(ov, (ox, oy))
        p.stdin.write(np.asarray(fr.convert("RGB")).tobytes())
    p.stdin.close(); p.wait()
    return pts[ip], pts[-1]

if __name__ == "__main__":
    json.dump({
        "altin": uret("g_altin", "altin", "ozel/altin_dikey.jpg", "ALTIN (ONS)", "2026 BAŞINDAN BUGÜNE", (255, 200, 60), 3200, 5500),
        "gumus": uret("g_gumus", "ons", "ozel/gumus_kulce1.jpg", "GÜMÜŞ (ONS)", "2026 BAŞINDAN BUGÜNE", (225, 232, 245), 36, 120),
    }, open("ozel/yilsonu/noktalar.json", "w"))
    print("tamam")
