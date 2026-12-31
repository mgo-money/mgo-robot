"""Yan yana kapak: solda dev yazi, sagda konuyu anlatan gorsel (ust uste degil).
kullanim: python3 kapak_yan.py cikti.jpg gorsel.jpg "SATIR1|SATIR2|SATIR3" [ok]"""
import sys
sys.path.insert(0, ".")
from PIL import Image, ImageDraw, ImageFilter
import efektler as E
W, H = 1280, 720
RENK = [(246,240,225),(255,204,0),(255,204,0)]
def kapak(cikti, gorsel, satirlar, ok=True, renkler=None, kutu=None):
    renkler = renkler or RENK
    bg = Image.new("RGB", (W, H), (10, 12, 18))
    im = Image.open(gorsel).convert("RGB")
    pw = 560
    if kutu: im = im.crop(kutu)
    o = max(pw / im.width, H / im.height)
    im = im.resize((int(im.width*o)+1, int(im.height*o)+1), Image.LANCZOS)
    im = im.crop(((im.width-pw)//2, (im.height-H)//2, (im.width-pw)//2+pw, (im.height-H)//2+H))
    bg.paste(im, (W-pw, 0))
    # sol kenar yumusatma (yazi alani temiz kalsin)
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    for x in range(120):
        d.line([(W-pw+x, 0), (W-pw+x, H)], fill=int(255*(1-x/120)))
    bg = Image.composite(Image.new("RGB", (W, H), (10,12,18)), bg, m)
    c = bg.convert("RGBA"); d = ImageDraw.Draw(c)
    n = len(satirlar); hh = 190 if n == 3 else 230; y0 = (H - hh*n)//2 + hh//2
    sz = 200
    while sz > 80:
        f = E.anton(sz)
        if max(d.textlength(t, font=f) for t in satirlar) <= 650: break
        sz -= 4
    hh = int(sz*1.08); y0 = (H - hh*n)//2 + hh//2
    for i, t in enumerate(satirlar):
        d.text((46, y0+i*hh), t, font=f, fill=renkler[min(i, len(renkler)-1)], anchor="lm", stroke_width=8, stroke_fill=(0,0,0))
    if ok:  # asagi inen kirmizi ok (gorselin ustunde, yazidan uzak)
        pts = [(800,110),(890,290),(970,220),(1070,450),(1150,380),(1195,540)]
        d.line(pts, fill=(235,40,40,255), width=22, joint="curve")
        d.polygon([(1225,600),(1120,520),(1215,480)], fill=(235,40,40,255))
    c.convert("RGB").save(cikti, quality=94)
if __name__ == "__main__":
    kapak(sys.argv[1], sys.argv[2], sys.argv[3].split("|"), ok=(len(sys.argv) < 5 or sys.argv[4] != "yok"))
