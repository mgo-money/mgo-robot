"""Arbitraj Short'u: Dubai'den Istanbul'a giden altin kulce haritasi (1080x1920, 30 fps)."""
import sys, json, math, subprocess
sys.path.insert(0, ".")
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np, imageio_ffmpeg
import efektler as E
FF = imageio_ffmpeg.get_ffmpeg_exe()
G, Y = 1080, 1920
SS = 2
LON0, LON1, LAT0, LAT1 = 23.0, 60.0, 16.5, 43.5
PXD = G / (LON1 - LON0)
PYD = PXD / math.cos(math.radians(30))
MAP_H = (LAT1 - LAT0) * PYD
MAP_Y0 = 360 + (940 - MAP_H) / 2
DUBAI = (55.27, 25.20)
IST = (28.98, 41.01)

def proj(lon, lat):
    return ((lon - LON0) * PXD, MAP_Y0 + (LAT1 - lat) * PYD)

def ulkeler():
    h = json.load(open("harita_veri.json", encoding="utf-8"))
    out = dict(h["kaba"])
    for k, v in h["ince"].items():
        out[k] = v
    return out

def taban():
    W, H = G * SS, Y * SS
    gr = Image.new("RGB", (1, Y))
    for y in range(Y):
        t = 1 - abs(y / Y - 0.5) * 2
        gr.putpixel((0, y), (int(14 + 16 * t), int(30 + 36 * t), int(62 + 64 * t)))
    im = gr.resize((W, H), Image.BILINEAR).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    for lon in range(24, 61, 4):
        x, _ = proj(lon, 0)
        d.line([(x * SS, MAP_Y0 * SS), (x * SS, (MAP_Y0 + MAP_H) * SS)], fill=(90, 120, 170, 26), width=2)
    for lat in range(18, 44, 4):
        _, yy = proj(0, lat)
        d.line([(0, yy * SS), (W, yy * SS)], fill=(90, 120, 170, 26), width=2)
    veri = ulkeler()
    vur = {"792": ((60, 88, 134), (227, 179, 65)), "784": ((60, 88, 134), (227, 179, 65))}
    for kod, u in veri.items():
        dolgu, kenar = vur.get(kod, ((48, 70, 112), (104, 134, 188)))
        for poly in u["p"]:
            ring = poly[0]
            pts = [(proj(lo, la)[0] * SS, proj(lo, la)[1] * SS) for lo, la in ring]
            if len(pts) < 3:
                continue
            d.polygon(pts, fill=dolgu + (255,))
            d.line(pts + [pts[0]], fill=kenar + (255,), width=(5 if kod in vur else 3) * SS // 2 + 1, joint="curve")
    im = im.resize((G, Y), Image.LANCZOS)
    d2 = ImageDraw.Draw(im)
    etk = [("TÜRKİYE", (39.0, 39.0), 50, (240, 230, 200)), ("SUUDİ ARABİSTAN", (44.0, 24.0), 34, (120, 146, 190)), ("İRAN", (54.0, 33.0), 40, (120, 146, 190)),
           ("IRAK", (43.6, 33.2), 32, (120, 146, 190)), ("MISIR", (29.2, 27.0), 30, (120, 146, 190)), ("SURİYE", (38.3, 35.2), 24, (120, 146, 190)),
           ("BAE", (54.2, 23.6), 28, (240, 230, 200)), ("UMMAN", (57.0, 20.3), 26, (120, 146, 190))]
    for ad, (lo, la), b, rn in etk:
        x, yy = proj(lo, la)
        d2.text((x, yy), ad, font=E.anton(b), fill=rn + (255,), anchor="mm", stroke_width=4, stroke_fill=(5, 10, 24, 255))
    return im

def rota():
    a, b = proj(*DUBAI), proj(*IST)
    cx, cy = (a[0] + b[0]) / 2 + 40, min(a[1], b[1]) - 230
    def p(t):
        return ((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * cx + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * cy + t * t * b[1])
    return p

def kulce(w=150, h=92):
    s = 5
    im = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    top = [(0.16 * w * s, 0.08 * h * s), (0.86 * w * s, 0.08 * h * s), (w * s, 0.42 * h * s), (0.0, 0.42 * h * s)]
    front = [(0.0, 0.42 * h * s), (w * s, 0.42 * h * s), (0.96 * w * s, 0.95 * h * s), (0.04 * w * s, 0.95 * h * s)]
    d.polygon(front, fill=(214, 160, 42, 255))
    for i in range(60):
        t = i / 59
        y0 = (0.42 + 0.53 * t) * h * s
        c = (int(244 - 60 * t), int(196 - 70 * t), int(70 - 40 * t), 255)
        d.line([(0.0 + 0.04 * w * s * t, y0), (w * s - 0.04 * w * s * t, y0)], fill=c, width=int(h * s * 0.53 / 55) + 1)
    d.polygon(top, fill=(255, 226, 120, 255))
    d.line(top + [top[0]], fill=(255, 244, 190, 255), width=5)
    d.line(front + [front[0]], fill=(150, 100, 20, 255), width=5)
    f = E.anton(int(h * s * 0.22))
    d.text((w * s / 2, 0.68 * h * s), "999.9", font=f, fill=(150, 98, 18, 255), anchor="mm")
    d.line([(0.10 * w * s, 0.47 * h * s), (0.52 * w * s, 0.47 * h * s)], fill=(255, 240, 170, 200), width=6)
    return im.resize((w, h), Image.LANCZOS)

def pin(d, xy, renk, r, ss=SS):
    x, y = xy
    d.ellipse((x - r * ss, y - r * ss, x + r * ss, y + r * ss), fill=renk + (255,), outline=(255, 255, 255, 255), width=4 * ss)

def uret(cikti="ozel/arbitraj/harita.mp4", sure=12.0, fps=30):
    tb = taban().convert("RGBA")
    p = rota()
    bar = kulce()
    N = 400
    yol = [p(i / N) for i in range(N + 1)]
    proc = subprocess.Popen([FF, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{G}x{Y}", "-r", str(fps), "-i", "-",
                             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "19", cikti], stdin=subprocess.PIPE)
    dub, ist = proj(*DUBAI), proj(*IST)
    for f in range(int(sure * fps)):
        t = f / fps
        u = E.yumusak(min(1.0, max(0.0, (t - 1.7) / 3.6)))
        fr = tb.copy()
        ov = Image.new("RGBA", (G * SS, Y * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        k = int(u * N)
        # kesikli rota (tamami silik), gidilen kisim parlak
        for i in range(0, N, 10):
            a, b = yol[i], yol[min(N, i + 5)]
            d.line([(a[0] * SS, a[1] * SS), (b[0] * SS, b[1] * SS)], fill=(227, 179, 65, 70), width=4 * SS)
        if k > 2:
            d.line([(x * SS, y * SS) for x, y in yol[:k]], fill=(255, 205, 90, 120), width=14 * SS, joint="curve")
            d.line([(x * SS, y * SS) for x, y in yol[:k]], fill=(255, 226, 140, 255), width=5 * SS, joint="curve")
        # pinler
        a1 = E.yumusak(min(1.0, max(0.0, (t - 0.5) / 0.5)))
        a2 = E.yumusak(min(1.0, max(0.0, (t - 1.0) / 0.5)))
        if a1 > 0:
            pin(d, (dub[0] * SS, dub[1] * SS), (226, 72, 61), 15 * a1)
        if a2 > 0:
            pin(d, (ist[0] * SS, ist[1] * SS), (46, 200, 120), 15 * a2)
        # varis nabzi
        if t > 5.3:
            nb = ((t - 5.3) % 1.3) / 1.3
            rr = (16 + 60 * nb) * SS
            d.ellipse((ist[0] * SS - rr, ist[1] * SS - rr, ist[0] * SS + rr, ist[1] * SS + rr), outline=(46, 200, 120, int(220 * (1 - nb))), width=5 * SS)
        ov = ov.resize((G, Y), Image.LANCZOS)
        fr.alpha_composite(ov)
        # etiketler (sabit)
        d2 = ImageDraw.Draw(fr)
        if a1 > 0.6:
            d2.text((dub[0] - 30, dub[1] + 4), "DUBAİ", font=E.anton(54), fill=(255, 255, 255, 255), anchor="rm", stroke_width=6, stroke_fill=(5, 10, 24, 255))
        if a2 > 0.6:
            d2.text((ist[0] + 60, ist[1] + 78), "İSTANBUL", font=E.anton(54), fill=(255, 255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(5, 10, 24, 255))
        # hareket eden kulce
        if 0 < u:
            i = min(N - 1, int(u * N))
            x0, y0 = yol[i]; x1, y1 = yol[min(N, i + 6)]
            ang = max(-16.0, min(16.0, -math.degrees(math.atan2(y1 - y0, x1 - x0)) * 0.25))
            sh = Image.new("RGBA", (220, 160), (0, 0, 0, 0))
            spr = bar.rotate(ang, expand=True, resample=Image.BICUBIC)
            gl = Image.new("RGBA", (spr.width + 90, spr.height + 90), (0, 0, 0, 0))
            gd = ImageDraw.Draw(gl); gd.ellipse((10, 10, gl.width - 10, gl.height - 10), fill=(255, 200, 60, 90))
            gl = gl.filter(ImageFilter.GaussianBlur(22))
            fr.alpha_composite(gl, (int(x0 - gl.width / 2), int(y0 - gl.height / 2)))
            fr.alpha_composite(spr, (int(x0 - spr.width / 2), int(y0 - spr.height / 2)))
        # cok hafif kamera yaklasmasi
        z = 1.0 + 0.035 * E.yumusak(min(1.0, t / sure))
        if z > 1.0005:
            cw, ch = G / z, Y / z
            fr = fr.crop((int((G - cw) / 2), int((Y - ch) / 2), int((G + cw) / 2), int((Y + ch) / 2))).resize((G, Y), Image.LANCZOS)
        proc.stdin.write(np.asarray(fr.convert("RGB")).tobytes())
    proc.stdin.close(); proc.wait()

if __name__ == "__main__":
    uret()
    print("tamam")
