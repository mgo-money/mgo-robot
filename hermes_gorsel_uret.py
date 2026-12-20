"""A101 Hermes Short gorselleri: yuklenen dosyalardan ozel/hermes_* uretir (dikey = bulanik zemin + net on plan)."""
import os
from PIL import Image, ImageFilter, ImageEnhance
U = "/mnt/user-data/uploads/"
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ozel")
W, H = 1080, 1920

def dikey(im, ad, yuk=None):
    im = im.convert("RGB")
    o = max(W / im.width, H / im.height)
    z = im.resize((int(im.width * o) + 1, int(im.height * o) + 1), Image.LANCZOS)
    x0, y0 = (z.width - W) // 2, (z.height - H) // 2
    z = z.crop((x0, y0, x0 + W, y0 + H)).filter(ImageFilter.GaussianBlur(40))
    z = ImageEnhance.Brightness(z).enhance(0.55)
    fw = W
    fh = int(im.height * fw / im.width)
    if fh > 1500:
        fh = 1500; fw = int(im.width * fh / im.height)
    on = im.resize((fw, fh), Image.LANCZOS)
    z.paste(on, ((W - fw) // 2, (H - fh) // 2 - 40))
    z.save(os.path.join(O, ad), quality=95)
    print(ad, (fw, fh))

a = Image.open(U + "9a584402-image.webp").convert("RGB")   # 2160x1215: sol = sahne fotografi, sag = gercek A101 afisi
dikey(a.crop((1080, 0, 2160, 1215)), "hermes_dikey_afis.jpg")
dikey(a.crop((0, 0, 1080, 1215)), "hermes_dikey_sahne.jpg")
dikey(Image.open(U + "01b8fe43-image.webp"), "hermes_dikey_cicek.jpg")
dikey(Image.open(U + "e6062de2-image.webp"), "hermes_dikey_detay.jpg")
# kapak: 1. gorselin ust kismi (alt kisimdaki "magazalarinda" yazisi kirpilir)
k = Image.open(U + "1eb46f34-image.png").convert("RGB")
k = k.crop((0, 0, k.width, 1500))
k.save(os.path.join(O, "hermes_kapak.jpg"), quality=95)
print("kapak", k.size)
