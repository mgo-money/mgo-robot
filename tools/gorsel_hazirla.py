"""Uzun video gorsellerini 1920x1080 kartlara cevirir: bulanik arka plan + keskin fotograf karti.
Kart solda ('sol') ya da sagda ('sag'); bos yarisi hareketli cizimler icindir."""
import os
import sys
from PIL import Image, ImageFilter, ImageDraw, ImageEnhance

W, H = 1920, 1080
EK = "/mnt/user-data/attachments/feb4c2b0-5785-5637-96d6-7881b24e1a70/"
KAYNAK = {
    "ozden": "834faf5d-image.jpg", "reklam": "339d3602-image.jpg", "gazete": "e3da768b-image.webp",
    "ozal": "4da9c057-image.jpg", "tarla": "44fc77e7-image.jpg", "mahkeme": "4770b6ff-image.webp",
    "ofis": "ba25d890-image.jpg", "thodex_ozer": "9832a071-image.jpg", "thodex_logo": "56f26eb5-image.jpg",
    "gozalti": "6b33ef77-image.jpg",
}
YER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ozel")


def kart(ad, yan):
    im = Image.open(EK + KAYNAK[ad]).convert("RGB")
    # bulanik zemin
    o = max(W / im.width, H / im.height)
    zemin = im.resize((int(im.width * o) + 1, int(im.height * o) + 1), Image.LANCZOS)
    x0, y0 = (zemin.width - W) // 2, (zemin.height - H) // 2
    zemin = zemin.crop((x0, y0, x0 + W, y0 + H)).filter(ImageFilter.GaussianBlur(38))
    ort = sum(zemin.convert("L").resize((1, 1)).getdata()) / 1.0
    if ort < 70:            # cok koyu fotograf (ornegin siyah logo): koyu zemin yerine mavi-gri gecis
        zemin = Image.new("RGB", (W, H))
        zd = ImageDraw.Draw(zemin)
        for yy in range(H):
            u = yy / H
            zd.line([(0, yy), (W, yy)], fill=(int(48 - 20 * u), int(74 - 28 * u), int(120 - 44 * u)))
    else:
        zemin = ImageEnhance.Brightness(zemin).enhance(0.62)
    # kart
    kh = 640
    ka = min(1.0, 860 / (im.width * kh / im.height)) if im.width * kh / im.height > 860 else 1.0
    kw = int(im.width * kh / im.height)
    if kw > 860:
        kw = 860
        kh = int(im.height * kw / im.width)
    foto = im.resize((kw, kh), Image.LANCZOS)
    cx = 560 if yan == "sol" else 1360
    cy = 450
    px, py = cx - kw // 2, cy - kh // 2
    golge = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(golge).rounded_rectangle([px + 10, py + 18, px + kw + 10, py + kh + 18], radius=10, fill=(0, 0, 0, 170))
    golge = golge.filter(ImageFilter.GaussianBlur(20))
    z = zemin.convert("RGBA")
    z.alpha_composite(golge)
    cer = Image.new("RGBA", (kw + 16, kh + 16), (255, 255, 255, 255))
    z.alpha_composite(cer, (px - 8, py - 8))
    z.paste(foto, (px, py))
    return z.convert("RGB")


def genel():
    im = Image.open(YER + "/uzun_3kacis_ham.png").convert("RGB")
    o = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * o) + 1, int(im.height * o) + 1), Image.LANCZOS)
    x0, y0 = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((x0, y0, x0 + W, y0 + H)).filter(ImageFilter.GaussianBlur(14))
    return ImageEnhance.Brightness(im).enhance(0.6)


if __name__ == "__main__":
    os.makedirs(YER, exist_ok=True)
    for ad in KAYNAK:
        for yan in ("sol", "sag"):
            kart(ad, yan).save(os.path.join(YER, f"vurgun_{ad}_{yan}.jpg"), quality=92)
    genel().save(os.path.join(YER, "vurgun_genel.jpg"), quality=92)
    print("tamam", len(KAYNAK) * 2 + 1)
