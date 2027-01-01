"""Arbitraj Short'u gorselleri: haber/iddia kartlari (sari isaretleyici + yaklasma), cubuk grafik, uyari karti, dikey altin klibi."""
import sys, os, math, subprocess
sys.path.insert(0, ".")
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, imageio_ffmpeg
import efektler as E, kuba_ortak as O
FF = imageio_ffmpeg.get_ffmpeg_exe()
G, Y = 1080, 1920
OUT = "ozel/arbitraj"
SER = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
INT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
KREM, KOYU = (248, 244, 232), (24, 30, 52)
ALTIN, KIRMIZI, YESIL, MAVI = (227, 179, 65), (196, 38, 46), (46, 160, 100), (28, 52, 110)

def sar(d, metin, font, en):
    sat, cur = [], ""
    for w in metin.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= en: cur = t
        else: sat.append(cur); cur = w
    if cur: sat.append(cur)
    return sat

def video(kareler, yol, fps=30):
    p = subprocess.Popen([FF, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{G}x{Y}", "-r", str(fps), "-i", "-",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "18", yol], stdin=subprocess.PIPE)
    for fr in kareler: p.stdin.write(np.asarray(fr.convert("RGB")).tobytes())
    p.stdin.close(); p.wait()

def statik(im, yol, sure, fps=30):
    video((im for _ in range(int(sure * fps))), yol, fps)

def haber_karti(ust, ust_renk, baslik, alt, vurgu, x0=60, y0=340, w=960, ss=2):
    """Gazete haber karti (2x cozunurluk). Doner: (RGBA tam ekran katman, vurgu kutusu [x0,y0,x1,y1] 1x koordinat)."""
    W, H = G * ss, Y * ss
    taban = O.koyu_zemin().resize((W, H), Image.BILINEAR)
    d = ImageDraw.Draw(taban)
    fb = ImageFont.truetype(SER, 74 * ss)
    fa = ImageFont.truetype(INT, 40 * ss)
    en = (w - 100) * ss
    sat = sar(d, baslik, fb, en)
    lh = int(74 * 1.28 * ss)
    h = 150 + 40 + len(sat) * lh // ss + 40 + (130 if alt else 40)
    # golge + kagit
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).rounded_rectangle(((x0 + 10) * ss, (y0 + 16) * ss, (x0 + w + 10) * ss, (y0 + h + 16) * ss), radius=26 * ss, fill=(0, 0, 0, 190))
    taban.alpha_composite(gl.filter(ImageFilter.GaussianBlur(18 * ss)))
    d = ImageDraw.Draw(taban)
    d.rounded_rectangle((x0 * ss, y0 * ss, (x0 + w) * ss, (y0 + h) * ss), radius=26 * ss, fill=KREM + (255,))
    d.rounded_rectangle((x0 * ss, y0 * ss, (x0 + w) * ss, (y0 + 120) * ss), radius=26 * ss, fill=ust_renk + (255,))
    d.rectangle((x0 * ss, (y0 + 70) * ss, (x0 + w) * ss, (y0 + 120) * ss), fill=ust_renk + (255,))
    d.text(((x0 + w // 2) * ss, (y0 + 60) * ss), ust, font=E.anton(72 * ss), fill=(255, 255, 255, 255), anchor="mm")
    d.line(((x0 + 50) * ss, (y0 + 150) * ss, (x0 + w - 50) * ss, (y0 + 150) * ss), fill=(150, 140, 110, 255), width=3 * ss)
    y = (y0 + 190) * ss
    kutu = None
    for s in sat:
        x = (x0 + 50) * ss
        for kel in s.split():
            kw = d.textlength(kel, font=fb)
            nz = lambda q: q.replace("İ", "I").replace("ı", "I").replace("i", "I").upper()
            if vurgu and nz(kel.strip(".,!?")) in [nz(v) for v in vurgu.split()]:
                asc, desc = fb.getmetrics()
                kb_ = [(x - 10 * ss) / ss, (y + 10 * ss) / ss, (x + kw + 10 * ss) / ss, (y + asc + desc - 6 * ss) / ss]
                kutu = kb_ if kutu is None else [min(kutu[0], kb_[0]), min(kutu[1], kb_[1]), max(kutu[2], kb_[2]), max(kutu[3], kb_[3])]
            d.text((x, y), kel, font=fb, fill=KOYU + (255,))
            x += kw + d.textlength(" ", font=fb)
        y += lh
    if alt:
        d.line(((x0 + 50) * ss, (y + 10 * ss), (x0 + w - 50) * ss, (y + 10 * ss)), fill=(150, 140, 110, 255), width=3 * ss)
        for i, s in enumerate(sar(d, alt, fa, en)):
            d.text(((x0 + 50) * ss, y + (34 + i * 52) * ss), s, font=fa, fill=(90, 84, 70, 255))
    return taban, kutu

def kadraj(katman, cx, cy, z):
    """katman 2x; (cx,cy) 1x merkez, z yaklasma -> 1080x1920."""
    ss = katman.width // G
    cw, ch = G / z, Y / z
    x0 = min(max(cx - cw / 2, 0), G - cw); y0 = min(max(cy - ch / 2, 0), Y - ch)
    return katman.crop((int(x0 * ss), int(y0 * ss), int((x0 + cw) * ss), int((y0 + ch) * ss))).resize((G, Y), Image.LANCZOS)

def zoom_isaret(yol, katman, kutu, sure=7.0, fps=30, t_yak=0.8, t_var=2.0, t_isaret=3.6, zmax=1.18):
    cx, cy = (kutu[0] + kutu[2]) / 2, (kutu[1] + kutu[3]) / 2
    ss = katman.width // G
    def kare():
        for f in range(int(sure * fps)):
            t = f / fps
            u = E.yumusak(min(1, max(0, (t - t_yak) / (t_var - t_yak))))
            z = 1 + (zmax - 1) * u
            fx_, fy_ = G / 2, Y / 2 + (cy - Y / 2) * u
            ov = katman.copy()
            p = E.yumusak(min(1, max(0, (t - t_var) / (t_isaret - t_var))))
            if p > 0:
                lay = Image.new("RGBA", ov.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
                x0, y0, x1, y1 = [v * ss for v in kutu]
                dd.rounded_rectangle((x0, y0, x0 + (x1 - x0) * p, y1), radius=10 * ss, fill=(255, 226, 0, 150))
                # carpma: sari, metnin altinda kalmasin diye multiply
                a = np.asarray(ov.convert("RGB")).astype(np.float32); l = np.asarray(lay).astype(np.float32)
                al = l[..., 3:4] / 255.0
                a = a * (1 - al) + (a * l[..., :3] / 255.0) * al
                ov = Image.fromarray(a.astype(np.uint8)).convert("RGBA")
            yield kadraj(ov, fx_, fy_, z)
    video(kare(), yol, fps)

def cubuk_grafik(yol, sure=10.0, fps=30, son=False):
    fa = E.anton(54)
    def kare():
        for f in range(int(sure * fps)):
            t = f / fps + (20 if son else 0)
            im = O.koyu_zemin(); d = ImageDraw.Draw(im)
            d.rounded_rectangle((60, 330, 1020, 1300), radius=30, fill=(12, 24, 52, 240), outline=ALTIN + (255,), width=4)
            d.text((540, 395), "ŞUBAT 2026 · GRAM ALTIN", font=E.anton(58), fill=ALTIN + (255,), anchor="mm")
            base, ymax = 1160, 560
            for cx, ad, val, renk, bas in ((330, "PİYASA", 7100, (110, 170, 255), 0.4), (750, "KAPALIÇARŞI", 7650, (226, 72, 61), 1.4)):
                u = E.yumusak(min(1, max(0, (t - bas) / 1.1)))
                hh = int(ymax * (val - 5500) / (7650 - 5500) * u)
                hh = max(hh, 2) if u > 0 else 0
                if hh: d.rounded_rectangle((cx - 130, base - hh, cx + 130, base), radius=16, fill=renk + (255,))
                d.text((cx, base + 46), ad, font=E.anton(54), fill=(235, 238, 248, 255), anchor="mm")
                if t > bas + 1.2:
                    d.text((cx, base - hh - 40), f"{val:,}".replace(",", ".") + " TL", font=E.anton(66), fill=(255, 255, 255, 255), anchor="mm")
            if t > 4.6:
                d.rounded_rectangle((90, 480, 520, 570), radius=18, fill=(226, 72, 61, 255))
                d.text((305, 525), "FARK: ~550 TL", font=E.anton(58), fill=(255, 255, 255, 255), anchor="mm")
                if son:
                    d.rounded_rectangle((90, 590, 520, 690), radius=18, fill=(227, 179, 65, 255))
                    d.text((305, 640), "KİLOGRAMDA ~12.000 $", font=E.anton(46), fill=(20, 24, 40, 255), anchor="mm")
            yield im
    video(kare(), yol, fps)

def kart_metin(yol, ust, ust_renk, satirlar, sure=8.0, ikon=None, renkler=None):
    im = O.koyu_zemin(); d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 340, 1020, 1280), radius=30, fill=(12, 24, 52, 240), outline=ALTIN + (255,), width=4)
    d.rounded_rectangle((60, 340, 1020, 450), radius=30, fill=ust_renk + (255,)); d.rectangle((60, 400, 1020, 450), fill=ust_renk + (255,))
    d.text((540, 396), ust, font=E.anton(64), fill=(255, 255, 255, 255), anchor="mm")
    y = 700 if len(satirlar) > 1 else 780
    if ikon == "uyari":
        cx, cy, r = 540, 640, 150
        d.polygon([(cx, cy - r), (cx + r * 1.05, cy + r * 0.75), (cx - r * 1.05, cy + r * 0.75)], fill=(255, 196, 0, 255), outline=(255, 255, 255, 255), width=8)
        d.rectangle((cx - 14, cy - 60, cx + 14, cy + 40), fill=(20, 20, 30, 255)); d.ellipse((cx - 17, cy + 58, cx + 17, cy + 92), fill=(20, 20, 30, 255))
        y = 900
    for i, s in enumerate(satirlar):
        col = (renkler[i] if renkler else (255, 255, 255))
        d.text((540, y), s, font=E.anton(150 if len(satirlar) == 1 else 128), fill=col + (255,), anchor="mm", stroke_width=3, stroke_fill=(5, 10, 24, 255))
        y += 160
    statik(im, yol, sure)

def iddia_kartlari(yol, sure=9.0, fps=30):
    """Uc iddia karti (sosyal medya gonderisi tadinda), sirayla belirir; yazilar sabit."""
    iddialar = [("Valizle altın getirenler köşeyi dönüyor!", 0.0), ("Dubai'den al, İstanbul'da sat: garanti kazanç!", 0.6), ("Herkes yapıyor, sen hâlâ yapmadın mı?", 1.2)]
    fb = ImageFont.truetype(INT, 52)
    def kare():
        for f in range(int(sure * fps)):
            t = f / fps
            im = O.koyu_zemin(); d = ImageDraw.Draw(im)
            for i, (m, bas) in enumerate(iddialar):
                u = E.yumusak(min(1, max(0, (t - bas) / 0.3)))
                if u <= 0: continue
                y0 = 330 + i * 330 + int((1 - u) * 60)
                lay = Image.new("RGBA", (G, Y), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
                ld.rounded_rectangle((70, y0 + 10, 1010, y0 + 300), radius=28, fill=(0, 0, 0, 140))
                ld.rounded_rectangle((60, y0, 1000, y0 + 290), radius=28, fill=KREM + (255,))
                ld.rounded_rectangle((60, y0, 1000, y0 + 70), radius=28, fill=KIRMIZI + (255,)); ld.rectangle((60, y0 + 40, 1000, y0 + 70), fill=KIRMIZI + (255,))
                ld.text((100, y0 + 36), "İDDİA", font=E.anton(44), fill=(255, 255, 255, 255), anchor="lm")
                ld.ellipse((96, y0 + 100, 176, y0 + 180), fill=(200, 190, 160, 255))
                for j, s in enumerate(sar(ld, m, fb, 740)[:3]):
                    ld.text((200, y0 + 100 + j * 62), s, font=fb, fill=KOYU + (255,))
                ld.text((900, y0 + 262), "♥  ↻", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 40), fill=(150, 140, 110, 255), anchor="rm")
                lay.putalpha(lay.getchannel("A").point(lambda v: int(v * u)))
                im.alpha_composite(lay)
            yield im
    video(kare(), yol, fps)

def dikey_klip(kaynak, yol, bas=1.0, sure=9.0):
    fc = (f"[0:v]scale={G}:{Y}:force_original_aspect_ratio=increase,crop={G}:{Y},boxblur=40:5,eq=brightness=-0.25[b];"
          f"[0:v]scale={G}:-2[f];[b][f]overlay=0:(H-h)/2,eq=saturation=1.1,format=yuv420p[v]")
    subprocess.run([FF, "-y", "-loglevel", "error", "-ss", str(bas), "-i", kaynak, "-filter_complex", fc, "-map", "[v]", "-an", "-t", str(sure), "-r", "30",
                    "-c:v", "libx264", "-crf", "19", yol], check=True)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    kt, kb = haber_karti("İDDİA", KIRMIZI, "YURT DIŞINDAN ALTIN GETİR, ARBİTRAJ YAP, KISA SÜREDE ZENGİN OL!", "Sosyal medyada dolaşan iddia", "ARBİTRAJ")
    print("kutu1", kb)
    zoom_isaret(f"{OUT}/haber_iddia.mp4", kt, kb, sure=8.0)
    kt, kb = haber_karti("EKONOMİ GAZETESİ", MAVI, "Altında makas tersine döndü", "Kilogramda fark eksi 300 dolara, gram altında 28 liraya ulaştı.", "makas tersine")
    print("kutu2", kb)
    zoom_isaret(f"{OUT}/haber_kapandi.mp4", kt, kb, sure=8.0, t_yak=0.6, t_var=1.6, t_isaret=3.0, zmax=1.15)
    iddia_kartlari(f"{OUT}/iddia_kartlari.mp4")
    cubuk_grafik(f"{OUT}/cubuk.mp4")
    cubuk_grafik(f"{OUT}/cubuk_son.mp4", sure=6.0, son=True)
    kart_metin(f"{OUT}/kart_fark.mp4", "ASIL FARK NEREDE?", (28, 52, 110), ["VERGİ", "+ MASRAF"], 9.0, None, [(227, 179, 65), (255, 255, 255)])
    kart_metin(f"{OUT}/kart_kg.mp4", "KİLOGRAMDA FARK", (196, 38, 46), ["~12.000 $"], 8.0, None, [(227, 179, 65)])
    kart_metin(f"{OUT}/kart_beyan.mp4", "BEYAN ETMEDEN", (196, 38, 46), ["KAÇAKÇILIK", "RİSKİ"], 8.0, "uyari", [(255, 196, 0), (255, 255, 255)])
    dikey_klip("ozel/arbitraj/aday/v_36529.mp4", f"{OUT}/altin_klip.mp4")
    print("tamam")
