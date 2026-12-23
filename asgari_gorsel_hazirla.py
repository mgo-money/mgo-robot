# Asgari ucret uzun videosu: yuklenen gorselleri ozel/asgari_*.jpg olarak hazirlar (marka/reklam temizligi dahil).
import os, cv2, numpy as np
from PIL import Image
U = "/mnt/user-data/uploads/"
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ozel")
L = {
 "kapak_foto": "c36e663f-image.png", "kart": "d1059345-image.jpg", "dolar": "b92eb661-image.jpg", "turkis": "6f4ea786-image.jpg",
 "tablo10": "1b967070-image.jpg", "hesap": "19a87076-image.jpg", "destek": "561f1d27-image.jpg", "tufe": "6a1fb9d0-image.jpg",
 "isci": "b2fb307a-image.webp", "market": "ed1fcdd3-image.jpg", "hizmet": "2430c1d9-image.jpg", "pahalandi": "07cacd19-image.jpg",
 "kira31": "5f278331-image.jpg", "kiralik": "3d609b2e-image.jpg", "salon": "d3528023-image.jpg", "kira40453": "83de85a4-image.jpg",
 "kira100": "f2a4b5c2-image.webp", "haberturk": "39a17f72-image.jpg", "kopru": "f76eb8d4-image.jpg",
 "degerleme_kart": "b5a67c2d-image.png", "degerleme_grafik": "1d8f86e7-image.jpg", "elektrik": "ede38525-image.jpg",
 "tcmb": "e4862d0e-image.png", "karahan": "fda990ba-image.jpg", "karahan_yazi": "c889485f-image.jpg", "issizlik": "0ad75c1b-image.jpg",
 "ekonomist": "fdaf7d52-image.jpg", "kepenk": "f3dcb527-image.jpg", "tl1": "ba41ee91-image.jpg", "tl2": "61d18480-image.jpg", "tl3": "b08619a7-image.jpg",
}

def ac(ad):
    return cv2.cvtColor(np.array(Image.open(U + L[ad]).convert("RGB")), cv2.COLOR_RGB2BGR)

def bulaniklastir(im, x0, y0, x1, y1):
    h, w = im.shape[:2]
    a, b, c, d = int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)
    roi = im[b:d, a:c]
    k = max(15, (min(roi.shape[:2]) // 2) * 2 + 1)
    im[b:d, a:c] = cv2.GaussianBlur(roi, (k, k), 0)
    im[b:d, a:c] = cv2.GaussianBlur(im[b:d, a:c], (k, k), 0)

def boya(im, x0, y0, x1, y1, r=5):
    h, w = im.shape[:2]
    m = np.zeros((h, w), np.uint8)
    m[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)] = 255
    return cv2.inpaint(im, m, r, cv2.INPAINT_TELEA)

def kaydet(ad, im):
    cv2.imwrite(os.path.join(O, f"asgari_{ad}.jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, 95])

for ad in L:
    im = ac(ad)
    h, w = im.shape[:2]
    if ad == "kiralik":
        bulaniklastir(im, 0.0, 0.0, 0.17, 0.06)     # ilan numarasi
        bulaniklastir(im, 0.0, 0.84, 0.22, 1.0)     # emlak firmasi logosu
    elif ad == "haberturk":
        im = im[: int(h * 0.885)]
    elif ad == "ekonomist":
        im = im[: int(h * 0.615)]
    elif ad == "hizmet":
        im = im[: h - 48]
    elif ad == "tablo10":
        im = im[: h - 62]
    elif ad == "destek":
        im[int(h*0.885):int(h*0.975), int(w*0.86):int(w*0.95)] = 255
    elif ad == "degerleme_kart":
        im = boya(im, 0.72, 0.88, 0.96, 0.96, 6)
    kaydet(ad, im)
print("tamam", len(L))
