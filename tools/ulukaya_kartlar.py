"""Ulukaya videosu: gazete karesi kartlari (A: tek buyuk kart, B: ust uste iki kucuk kart) - 1080x1920."""
import os
from PIL import Image, ImageDraw, ImageFilter
W, H = 1080, 1920
YER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ozel")


def zemin():
    z = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(z)
    for y in range(H):
        u = y / H
        d.line([(0, y), (W, y)], fill=(int(44 - 22 * u), int(74 - 34 * u), int(124 - 46 * u)))
    return z.convert("RGBA")


def yerlestir(z, yol, kutu, hiza="orta"):
    x, y, kw_, kh_ = kutu
    im = Image.open(os.path.join(YER, yol)).convert("RGB")
    o = min(kw_ / im.width, kh_ / im.height)
    w, h = int(im.width * o), int(im.height * o)
    b = im.resize((w, h), Image.LANCZOS)
    if o > 1.2:
        b = b.filter(ImageFilter.UnsharpMask(radius=2, percent=90, threshold=2))
    px = x + (kw_ - w) // 2 if hiza == "orta" else x
    py = y + (kh_ - h) // 2
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(g).rounded_rectangle([px + 8, py + 14, px + w + 8, py + h + 14], radius=8, fill=(0, 0, 0, 170))
    z.alpha_composite(g.filter(ImageFilter.GaussianBlur(16)))
    z.alpha_composite(Image.new("RGBA", (w + 16, h + 16), (255, 255, 255, 255)), (px - 8, py - 8))
    z.paste(b, (px, py))


BUYUK_Y = (40, 340, 1000, 640)     # yatay buyuk kutu
BUYUK_D = (30, 340, 680, 820)      # dikey: sagda sayi sutunu bos
BUYUK_M = (40, 340, 1000, 700)     # dikey ortada
UST = (100, 340, 880, 400)
ALT = (100, 770, 880, 400)


def tek(ad, yol, kutu):
    z = zemin()
    yerlestir(z, yol, kutu)
    z.convert("RGB").save(os.path.join(YER, ad), quality=93)


def cift(ad, yol1, yol2):
    z = zemin()
    yerlestir(z, yol1, UST)
    yerlestir(z, yol2, ALT)
    z.convert("RGB").save(os.path.join(YER, ad), quality=93)


def logolar():
    z = Image.new("RGB", (1000, 400), (255, 255, 255))
    a = Image.open(os.path.join(YER, "ulukaya_chobani_logo.jpg")).convert("RGB")
    b = Image.open(os.path.join(YER, "ulukaya_fener_logo.jpg")).convert("RGB")
    a = a.resize((560, int(a.height * 560 / a.width)), Image.LANCZOS)
    b = b.resize((300, 300), Image.LANCZOS)
    z.paste(a, (30, (400 - a.height) // 2))
    z.paste(b, (650, 50))
    z.save(os.path.join(YER, "ulukaya_ikili_logo.jpg"), quality=93)


def ilic_tam():
    im = Image.open(os.path.join(YER, "ulukaya_ilic.jpg")).convert("RGB")
    o = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * o) + 1, int(im.height * o) + 1), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 80, 2))
    x0, y0 = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((x0, y0, x0 + W, y0 + H)).convert("RGBA")
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    for y in range(H):
        a = int(max(0, (y - 900) / 1020) * 200)
        d.line([(0, y), (W, y)], fill=(8, 16, 36, a))
    im.alpha_composite(g)
    im.convert("RGB").save(os.path.join(YER, "ulukaya_ilic_tam.jpg"), quality=93)


if __name__ == "__main__":
    logolar()
    ilic_tam()
    tek("ulukayak_s1a.jpg", "ulukaya_portre_sapka.jpg", BUYUK_M)
    cift("ulukayak_s1b.jpg", "ulukaya_portre_sapka.jpg", "ulukaya_stadyum.jpg")
    tek("ulukayak_s2.jpg", "ulukaya_portre_resmi.jpg", BUYUK_D)
    tek("ulukayak_s3a.jpg", "ulukaya_raf.jpg", BUYUK_Y)
    cift("ulukayak_s3b.jpg", "ulukaya_raf.jpg", "ulukaya_yogurt_kutu.jpg")
    tek("ulukayak_s4a.jpg", "ulukaya_stadyum.jpg", BUYUK_Y)
    cift("ulukayak_s4b.jpg", "ulukaya_stadyum.jpg", "ulukaya_ikili_logo.jpg")
    tek("ulukayak_s6a.jpg", "ulukaya_fabrika.jpg", BUYUK_Y)
    cift("ulukayak_s6b.jpg", "ulukaya_fabrika.jpg", "ulukaya_chobani_sanat.jpg")
    tek("ulukayak_s7.jpg", "ulukaya_chobani_sanat.jpg", BUYUK_D)
    tek("ulukayak_s8.jpg", "ulukaya_portre_sapka.jpg", BUYUK_M)
    tek("ulukayak_s9.jpg", "ulukaya_portre_sapka.jpg", BUYUK_D)
    print("tamam")
