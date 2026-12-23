# Asgari ucret uzun video kapagi (1280x720): yazisiz foto + ortada buyuk, foto renklerinden farkli (limon yesili/beyaz) yazi.
import os
from PIL import Image, ImageDraw, ImageFilter
import kapak as K
W, H = 1280, 720
KLASOR = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(KLASOR, "ozel", "asgari_kapak_foto.jpg")).convert("RGB")
o = max(W / im.width, H / im.height)
im = im.resize((int(im.width * o) + 1, int(im.height * o) + 1), Image.LANCZOS)
x, y = (im.width - W) // 2, (im.height - H) // 2
k = im.crop((x, y, x + W, y + H)).convert("RGBA")
# merkezde hafif koyu yumusak leke (yazi okunsun, foto gorunur kalsin)
leke = Image.new("L", (W, H), 0)
ImageDraw.Draw(leke).ellipse([90, 120, W - 90, H - 110], fill=120)
leke = leke.filter(ImageFilter.GaussianBlur(70))
k = Image.composite(Image.new("RGBA", (W, H), (0, 0, 0, 255)), k, leke)
d = ImageDraw.Draw(k)
LIM = (186, 255, 40); BEYAZ = (255, 255, 255); SIYAH = (8, 8, 8)

def satir(s, boyut, renk, cy, kontur=12):
    f = K.font(boyut)
    d.text((W // 2, cy), s, font=f, fill=renk, anchor="mm", stroke_width=kontur, stroke_fill=SIYAH)

satir("ASGARİ ÜCRET", 142, BEYAZ, 235)
satir("AÇIKLANDI!", 190, LIM, 405)
# alt bant: limon yesili zemin, siyah yazi
f = K.font(78)
metin = "ZAM MI, TUZAK MI?"
tw = d.textlength(metin, font=f)
d.rounded_rectangle([W // 2 - tw / 2 - 46, 520, W // 2 + tw / 2 + 46, 626], radius=28, fill=LIM, outline=SIYAH, width=6)
d.text((W // 2, 574), metin, font=f, fill=SIYAH, anchor="mm")
os.makedirs(os.path.join(KLASOR, "kapak_aday"), exist_ok=True)
k.convert("RGB").save(os.path.join(KLASOR, "kapak_aday", "uzun_asgari_kapak.jpg"), quality=94)
print("tamam")
