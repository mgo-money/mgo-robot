"""Baykar Shorts: 9:16 gorseller tam ekran, digerleri gazete karesi (1080x1920). AI uretimi gorsellere kucuk 'TEMSILI' etiketi."""
import os
from PIL import Image, ImageDraw, ImageFilter
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kapak import font
from tools.ulukaya_kartlar import zemin, yerlestir, W, H, YER

def etiket(im):
    d = ImageDraw.Draw(im)
    f = font(30); t = "TEMSİLİ GÖRSEL"
    bb = d.textbbox((0, 0), t, font=f)
    w, h = bb[2] - bb[0] + 36, bb[3] - bb[1] + 22
    r = Image.new("RGBA", (w, h), (0, 0, 0, 0)); rd = ImageDraw.Draw(r)
    rd.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=(10, 14, 28, 190))
    rd.text((18 - bb[0], 11 - bb[1]), t, font=f, fill=(244, 241, 232, 255))
    im.alpha_composite(r, (W - w - 28, 28))

def tam(ad, yol, temsili):
    im = Image.open(os.path.join(YER, yol)).convert("RGB")
    o = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * o) + 1, int(im.height * o) + 1), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 80, 2))
    x0, y0 = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((x0, y0, x0 + W, y0 + H)).convert("RGBA")
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=(8, 16, 36, int(max(0, (y - 1150) / 770) * 210)))
    im.alpha_composite(g)
    if temsili: etiket(im)
    im.convert("RGB").save(os.path.join(YER, ad), quality=93)

def kart(ad, yol, kutu, temsili=False):
    z = zemin(); yerlestir(z, yol, kutu)
    if temsili: etiket(z)
    z.convert("RGB").save(os.path.join(YER, ad), quality=93)

YATAY = (40, 340, 1000, 640)
KUCUK = (140, 340, 800, 540)
DIKEY34 = (40, 300, 1000, 900)

if __name__ == "__main__":
    tam("baykark_s1.jpg", "baykar_b10.jpg", True)
    kart("baykark_s2.jpg", "baykar_b2.jpg", YATAY)
    kart("baykark_s3a.jpg", "baykar_b3.jpg", KUCUK)
    kart("baykark_s3b.jpg", "baykar_b5.jpg", YATAY)
    tam("baykark_s4.jpg", "baykar_b1.jpg", True)
    kart("baykark_s5a.jpg", "baykar_b4.jpg", YATAY)
    tam("baykark_s5b.jpg", "baykar_b8.jpg", True)
    tam("baykark_s5c.jpg", "baykar_b9.jpg", True)
    kart("baykark_s6.jpg", "baykar_b7.jpg", YATAY)
    kart("baykark_s7.jpg", "baykar_b11.jpg", DIKEY34, True)
    tam("baykark_s8.jpg", "baykar_kapak_foto.jpg", True)
    print("tamam")
