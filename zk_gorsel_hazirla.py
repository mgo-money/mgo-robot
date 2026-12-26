"""Z kusagi uzun videosu icin gorselleri hazirlar: ozel/zk_<ad>.jpg
- Ekran goruntulerini ilgili bolume kirpar (durum cubugu, tarayici cubugu, kur seridi, reklam, yuzen dugmeler cikar).
- ChatGPT gorsellerini 1920x1080'e buyutur; logo, marka ve fiyat etiketlerini temizler.
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageFilter

KLASOR = os.path.dirname(os.path.abspath(__file__))
YUK = "/mnt/user-data/uploads"
OZEL = os.path.join(KLASOR, "ozel")
os.makedirs(OZEL, exist_ok=True)

# (ad, kaynak, kirpma kutusu (x0,y0,x1,y1), temizlenecek dikdortgenler [(x0,y0,x1,y1)] - kirpilmis gorsel degil KAYNAK koordinati)
EKRAN = [
    ("neet", "7fe2a007-image.jpg", (0, 1150, 1320, 2490), [(1170, 2200, 1320, 2380)]),
    ("neet_text", "7fe2a007-image.jpg", (0, 1150, 1320, 1985), []),
    ("neet_graf", "7fe2a007-image.jpg", (0, 1985, 1320, 2490), []),
    ("memnun", "4a7c32c1-image.jpg", (0, 1790, 1319, 2150), []),
    ("istihdam", "a0287f44-image.jpg", (0, 235, 1320, 640), []),
    ("tepav1", "8b18b32a-image.png", (0, 860, 1320, 1510), []),
    ("tepav2", "1b2be643-image.jpg", (0, 340, 1320, 1130), []),
    ("tepav3", "1b2be643-image.jpg", (0, 1200, 1320, 1830), []),
    ("yesilay", "b0100808-image.jpg", (0, 0, 1093, 1100), []),
    ("bloom", "90184c4c-image.png", (0, 800, 1320, 1950), []),
    ("telefon_haber", "0bab7ddd-image.jpg", (0, 0, 817, 960), []),
    ("oto_haber", "0bab7ddd-image.jpg", (0, 990, 817, 1650), []),
    ("ev_haber", "872b66ea-image.jpg", (0, 0, 1320, 700), []),
    ("ay148", "74a6a081-image.jpg", (0, 0, 1320, 399), []),
]

# ChatGPT gorselleri: ad, kaynak, temizleme isleri
GPT = [
    ("uyuyan", "09fb6d47-image.png"),
    ("kanepe", "08bd7b84-image.png"),
    ("ilan", "a5303601-image.png"),
    ("sosyal", "129dde3a-image.png", [("sil", (415, 225, 710, 430))]),
    ("kafe", "51888267-image.png"),
    ("yagmur", "c6b295c7-image.png"),
    ("diploma_oda", "06fad4a3-image.png"),
    ("emlak", "063e1ae2-image.png", [("fiyat_bulaniklastir", None)]),
    ("araba", "fad76f93-image.png", [("bulanik", (1030, 495, 1120, 548))]),
    ("sokak", "dd55ecf8-image.png"),
    ("telefon", "368252d6-image.png"),
]


def kaydet(im, ad):
    yol = os.path.join(OZEL, f"zk_{ad}.jpg")
    im.convert("RGB").save(yol, quality=95, subsampling=0)
    print("ok", ad, im.size)


def ekran_hazirla():
    for ad, kay, kutu, silinecek in EKRAN:
        im = Image.open(os.path.join(YUK, kay)).convert("RGB")
        if silinecek:
            arr = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
            maske = np.zeros(arr.shape[:2], np.uint8)
            for (x0, y0, x1, y1) in silinecek:
                maske[y0:y1, x0:x1] = 255
            arr = cv2.inpaint(arr, maske, 5, cv2.INPAINT_TELEA)
            im = Image.fromarray(cv2.cvtColor(arr, cv2.COLOR_BGR2RGB))
        im = im.crop(kutu)
        if ad == "yesilay":
            from PIL import ImageFilter as _IF
            for (a, b, c, d) in [(0.30, 0.33, 0.58, 0.46), (0.04, 0.27, 0.21, 0.44)]:
                bx = (int(a * im.width), int(b * im.height), int(c * im.width), int(d * im.height))
                im.paste(im.crop(bx).filter(_IF.GaussianBlur(14)), bx)
        # netlik: 1.5x buyut (yakinlasmada yumusamasin)
        im = im.resize((int(im.width * 1.5), int(im.height * 1.5)), Image.LANCZOS)
        im = im.filter(ImageFilter.UnsharpMask(radius=1.4, percent=70, threshold=2))
        kaydet(im, ad)


def gpt_hazirla():
    for kayit in GPT:
        ad, kay = kayit[0], kayit[1]
        isler = kayit[2] if len(kayit) > 2 else []
        im = Image.open(os.path.join(YUK, kay)).convert("RGB")
        arr = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
        for tur, kutu in isler:
            if tur == "sil":
                x0, y0, x1, y1 = kutu
                maske = np.zeros(arr.shape[:2], np.uint8)
                maske[y0:y1, x0:x1] = 255
                arr = cv2.inpaint(arr, maske, 9, cv2.INPAINT_TELEA)
                bl = cv2.GaussianBlur(arr, (0, 0), 6)
                kar = np.zeros(arr.shape[:2], np.float32)
                kar[y0:y1, x0:x1] = 1.0
                kar = cv2.GaussianBlur(kar, (0, 0), 8)[..., None]
                arr = (arr * (1 - kar) + bl * kar).astype(np.uint8)
            elif tur == "bulanik":
                x0, y0, x1, y1 = kutu
                parca = arr[y0:y1, x0:x1]
                arr[y0:y1, x0:x1] = cv2.GaussianBlur(parca, (0, 0), 9)
            elif tur == "fiyat_bulaniklastir":
                hsv = cv2.cvtColor(arr, cv2.COLOR_BGR2HSV)
                k1 = cv2.inRange(hsv, (0, 110, 110), (10, 255, 255))
                k2 = cv2.inRange(hsv, (170, 110, 110), (180, 255, 255))
                m = cv2.bitwise_or(k1, k2)
                m = cv2.dilate(m, np.ones((9, 9), np.uint8), iterations=2)
                m[:, :850] = 0  # sol (kisi) tarafina dokunma
                bl = cv2.GaussianBlur(arr, (0, 0), 14)
                kar = cv2.GaussianBlur(m.astype(np.float32) / 255.0, (0, 0), 3)[..., None]
                arr = (arr * (1 - kar) + bl * kar).astype(np.uint8)
        im = Image.fromarray(cv2.cvtColor(arr, cv2.COLOR_BGR2RGB))
        if ad != "telefon":
            im = im.resize((1920, 1080), Image.LANCZOS)
            im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
        kaydet(im, ad)


if __name__ == "__main__":
    ekran_hazirla()
    gpt_hazirla()
