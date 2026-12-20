"""Kofteci Yusuf Short'u icin iki aciklama karti (panoya igneli asilir). Yerel calistirilir, cikti ozel/ icinde."""
from PIL import Image, ImageDraw, ImageFont
import os
K = os.path.dirname(os.path.abspath(__file__))
INTER = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
if not os.path.exists(INTER):
    INTER = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
ANTON = os.path.join(K, "fontlar", "Anton-Regular.ttf")


def sar(d, metin, font, en):
    satir, cur = [], ""
    for w in metin.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= en:
            cur = t
        else:
            satir.append(cur)
            cur = w
    satir.append(cur)
    return satir


def kart(yol, etiket, alt_etiket, metin, renk):
    W, H = 1000, 900
    im = Image.new("RGB", (W, H), (250, 247, 238))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 150], fill=renk)
    d.text((W // 2, 50), etiket, font=ImageFont.truetype(ANTON, 76), fill=(255, 255, 255), anchor="mm")
    d.text((W // 2, 120), alt_etiket, font=ImageFont.truetype(INTER, 32), fill=(255, 235, 225), anchor="mm")
    d.text((70, 260), "\u201C", font=ImageFont.truetype(ANTON, 240), fill=renk, anchor="lm")
    f = ImageFont.truetype(INTER, 100)
    en = W - 150
    satir = sar(d, metin, f, en)
    while len(satir) * 125 > 600 and f.size > 50:
        f = ImageFont.truetype(INTER, f.size - 4)
        satir = sar(d, metin, f, en)
    y = 330 + (560 - len(satir) * int(f.size * 1.25)) // 2
    for s in satir:
        d.text((W // 2, y), s, font=f, fill=(24, 30, 52), anchor="mm")
        y += int(f.size * 1.25)
    im.save(yol, quality=95)


kart(os.path.join(K, "ozel", "kofteci_kart_sirket.jpg"), "ŞİRKETİN SAVUNMASI", "KÖFTECİ YUSUF · 10 EKİM 2024",
     "İddia edildiği gibi bir tağşiş yapılması mümkün değil.", (196, 38, 46))
kart(os.path.join(K, "ozel", "kofteci_kart_akkas.jpg"), "YUSUF AKKAŞ", "SÖZCÜ TV'YE KONUŞTU",
     "Başıma ne getirildiğini bilmiyorum… Ben garip bir kuşum.", (28, 52, 110))
print("ok")
