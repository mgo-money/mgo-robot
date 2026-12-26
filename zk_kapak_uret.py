# Z kusagi uzun video kapagi (1280x720): sokak fotosu gorunur, ortada buyuk yazi (camgobegi/beyaz/mercan bandi).
import os
from PIL import Image, ImageDraw, ImageFilter
import kapak as K
W, H = 1280, 720
KLASOR = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(KLASOR, "ozel", "zk_sokak.jpg")).convert("RGB")
o = max(W / im.width, H / im.height) * 1.5
im = im.resize((int(im.width * o) + 1, int(im.height * o) + 1), Image.LANCZOS)
x, y = (im.width - W) // 2, im.height - H
k = im.crop((x, y, x + W, y + H)).convert("RGBA")
leke = Image.new("L", (W, H), 0)
ImageDraw.Draw(leke).ellipse([60, 250, W - 60, H + 40], fill=120)
leke = leke.filter(ImageFilter.GaussianBlur(70))
k = Image.composite(Image.new("RGBA", (W, H), (0, 0, 0, 255)), k, leke)
d = ImageDraw.Draw(k)
CAM = (0, 232, 255); BEYAZ = (255, 255, 255); SIYAH = (8, 8, 8); MERCAN = (255, 72, 88)

def satir(s, boyut, renk, cy, kontur=12):
    d.text((W // 2, cy), s, font=K.font(boyut), fill=renk, anchor="mm", stroke_width=kontur, stroke_fill=SIYAH)

satir("Z KUŞAĞI NEDEN", 104, BEYAZ, 300)
satir("ÇALIŞMIYOR?", 160, CAM, 450)
f = K.font(58)
metin = "2,7 MİLYON GENÇ NE OKUYOR NE ÇALIŞIYOR"
while d.textlength(metin, font=f) > W - 150:
    f = K.font(f.size - 2)
tw = d.textlength(metin, font=f)
d.rounded_rectangle([W // 2 - tw / 2 - 34, 574, W // 2 + tw / 2 + 34, 680], radius=26, fill=MERCAN, outline=SIYAH, width=6)
d.text((W // 2, 627), metin, font=f, fill=BEYAZ, anchor="mm", stroke_width=3, stroke_fill=SIYAH)
os.makedirs(os.path.join(KLASOR, "kapak_aday"), exist_ok=True)
k.convert("RGB").save(os.path.join(KLASOR, "kapak_aday", "uzun_zkusagi_kapak.jpg"), quality=94)
print("tamam")
