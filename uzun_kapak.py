"""Uzun video kapagi (1280x720). Kullanim: python uzun_kapak.py cikis.jpg"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
K = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(K, "fontlar", "Anton-Regular.ttf")
GOLD, WHITE = (242, 192, 62), (255, 255, 255)

def f(n):
    try: return ImageFont.truetype(FONT, n)
    except Exception: return ImageFont.load_default()

def yap(cikis):
    W, H = 1280, 720
    im = Image.new("RGB", (W, H), (6, 12, 30))
    d = ImageDraw.Draw(im)
    for y in range(H):  # koyu lacivertten siyaha
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(10 - 6 * t), int(22 - 14 * t), int(52 - 30 * t)))
    # sag tarafta buyuk "3"
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.text((880, 70), "3", font=f(560), fill=(242, 192, 62, 255))
    glow = g.filter(ImageFilter.GaussianBlur(28)); im.paste(glow, (0, 0), glow); im.paste(g, (0, 0), g)
    d = ImageDraw.Draw(im)
    sat = [("ZENGİN OLMAK", WHITE, 120), ("ZOR MU?", GOLD, 160), ("BU 3 KURALI BİL", WHITE, 74)]
    y = 90
    for t, c, n in sat:
        for dx, dy in ((5, 5),):
            d.text((60 + dx, y + dy), t, font=f(n), fill=(0, 0, 0))
        d.text((60, y), t, font=f(n), fill=c)
        y += int(n * 1.28)
    d.rectangle([60, H - 70, 330, H - 62], fill=GOLD)
    d.text((60, H - 60), "MGO FİNANS", font=f(34), fill=GOLD)
    im.save(cikis, quality=92)

if __name__ == "__main__":
    yap(sys.argv[1] if len(sys.argv) > 1 else "uzun_kapak.jpg")
