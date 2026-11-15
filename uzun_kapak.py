"""Uzun video kapak adaylari (1280x720): Pixabay fotografi (etiket eslesmeli) + buyuk yazi. Kullanim: uret | uygula <1|2>"""
import os, sys, requests
from PIL import Image, ImageDraw, ImageFilter
import robot as R
import kapak as K
import telegram

KLASOR = os.path.dirname(os.path.abspath(__file__))
ADAY = os.path.join(KLASOR, "kapak_aday")
W, H = 1280, 720
ADAYLAR = {
    1: {"arama": "money", "satirlar": [("ZENGİNLER", "w"), ("BUNU SAKLIYOR", "y")], "rozet": "3 KURAL"},
    2: {"arama": "dollar", "satirlar": [("ZENGİN OLMAK", "w"), ("ZOR DEĞİL!", "y")], "rozet": "3 KURAL"},
}
YASAK = {"child", "children", "kid", "kids", "baby", "boy", "girl", "woman", "man", "people", "person", "casino", "gambling"}


def foto_al(arama, cikis):
    anahtar = R.pixabay_anahtari()
    adaylar = []
    for h in R._pixabay_ara("foto", arama, anahtar):
        et = h.get("tags", "")
        kel = {t.strip() for t in et.lower().replace(",", " ").split()}
        if kel & YASAK or not R.etiket_uyar(arama, et):
            continue
        if h.get("imageWidth", 0) < h.get("imageHeight", 1) * 1.3:
            continue
        adaylar.append(h)
    adaylar.sort(key=lambda h: -(h.get("downloads", 0) + 20 * h.get("likes", 0)))
    for h in adaylar[:6]:
        r = requests.get(h.get("largeImageURL") or h["webformatURL"], timeout=60)
        if r.status_code == 200 and len(r.content) > 30000:
            open(cikis, "wb").write(r.content)
            return cikis
    return None


def yaz(d, xy, s, boyut, renk):
    f = K.font(boyut)
    d.text(xy, s, font=f, fill=renk, stroke_width=10, stroke_fill=(10, 10, 10))


def yap(no):
    a = ADAYLAR[no]
    os.makedirs(ADAY, exist_ok=True)
    yol = foto_al(a["arama"], os.path.join(ADAY, f"foto_{no}.jpg"))
    if not yol:
        raise SystemExit("foto bulunamadi: " + a["arama"])
    f = Image.open(yol).convert("RGB")
    o = max(W / f.width, H / f.height)
    f = f.resize((int(f.width * o) + 1, int(f.height * o) + 1))
    x, y = (f.width - W) // 2, (f.height - H) // 2
    k = f.crop((x, y, x + W, y + H)).convert("RGBA")
    # sol tarafa hafif koyu-seffaf serit (yazi okunsun; foto parlak kalir)
    gr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gr)
    for i in range(W):
        al = int(150 * max(0.0, 1 - i / (W * 0.75)))
        gd.line([(i, 0), (i, H)], fill=(0, 0, 0, al))
    k = Image.alpha_composite(k, gr)
    d = ImageDraw.Draw(k)
    ys = 120
    for s, r in a["satirlar"]:
        yaz(d, (55, ys), s, 150, (255, 255, 255) if r == "w" else (255, 205, 40))
        ys += 175
    # rozet: sari daire icinde "3 KURAL"
    d.rounded_rectangle((55, 520, 470, 640), radius=30, fill=(255, 205, 40), outline=(10, 10, 10), width=6)
    d.text((262, 578), a["rozet"], font=K.font(80), fill=(10, 10, 10), anchor="mm")
    cikis = os.path.join(ADAY, f"uzun_kapak_{no}.jpg")
    k.convert("RGB").save(cikis, quality=93)
    return cikis


if __name__ == "__main__":
    if sys.argv[1] == "uret":
        for no in ADAYLAR:
            p = yap(no)
            telegram.gonder(f"Uzun video kapak adayi {no}", p)
    elif sys.argv[1] == "uygula":
        import youtube_yukle as yy
        no = int(sys.argv[2])
        p = os.path.join(ADAY, f"uzun_kapak_{no}.jpg")
        yy.kapak_degistir("uzun_zengin.mp4", p)
        telegram.gonder(f"Uzun videonun kapagi {no}. adayla degistirildi.", p)
