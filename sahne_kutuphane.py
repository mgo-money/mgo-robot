# Onayli sahne gorsel kutuphanesi
#
# Robot gorsele BAKAMAZ, sadece Pixabay etiketlerini okur. Etiketler yanlis olabilir (gol fotografina "bank").
# Bu yuzden her konu icin adaylar bir kez toplanir, Claude tablolari GOZLE kontrol eder ve uygun olanlar
# sahne_kutuphane.json'a yazilir. Robot sahne gorselini ONCE bu onayli listeden secer.
#
#   python sahne_kutuphane.py aday [kategori,kategori]  -> kontrol/sahne_aday/<kategori>.jpg + .json
#
import io
import json
import os
import re
import sys

import requests
from PIL import Image, ImageDraw, ImageFont

KLASOR = os.path.dirname(os.path.abspath(__file__))
KUTUPHANE = os.path.join(KLASOR, "sahne_kutuphane.json")

# kategori: (Pixabay'de aranacaklar, sahne aramasinda bu kelimeler gecerse bu kategori kullanilir)
KATEGORILER = {
    "kredi_karti": (["credit card payment", "credit card", "card payment", "payment terminal", "contactless payment"],
                    ["credit card", "card", "payment terminal", "pos", "contactless", "paying"]),
    "para_sayma": (["counting money", "counting cash", "money counting machine", "banknotes"],
                   ["counting", "banknote", "banknotes", "cash", "money"]),
    "dolar": (["dollar bills", "us dollar", "hundred dollar"], ["dollar", "dollars"]),
    "euro": (["euro banknotes", "euro money"], ["euro"]),
    "altin": (["gold bars", "gold bullion", "gold coins"], ["gold", "bullion"]),
    "banka": (["bank building", "bank interior", "bank branch", "atm machine"],
              ["bank", "atm", "vault", "teller"]),
    "borsa": (["stock market chart", "trading screen", "stock exchange", "candlestick chart", "trader monitors"],
              ["stock", "trading", "trader", "traders", "chart", "charts", "exchange", "candlestick", "graph", "crash"]),
    "is_toplantisi": (["business meeting", "business handshake", "signing contract", "business negotiation"],
                      ["meeting", "handshake", "deal", "contract", "signing", "negotiation", "agreement", "boardroom"]),
    "ofis": (["office work", "businessman laptop", "office team", "businessman thinking"],
             ["office", "laptop", "businessman", "businesswoman", "executive", "thinking", "businessmen"]),
    "plaza": (["skyscrapers", "financial district", "corporate building", "business district"],
              ["skyscraper", "skyscrapers", "plaza", "district", "skyline", "corporate", "wall street"]),
    "market": (["supermarket shopping", "grocery store", "price tags", "shopping cart", "supermarket checkout"],
               ["supermarket", "grocery", "price", "prices", "cart", "checkout", "cashier", "inflation", "groceries"]),
    "alisveris": (["shopping mall", "shopping bags", "online shopping"],
                  ["shopping", "mall", "bags", "online", "ecommerce"]),
    "hesap_fatura": (["calculator finance", "paying bills", "budget planning", "tax documents"],
                     ["calculator", "bill", "bills", "budget", "tax", "taxes", "invoice", "paperwork", "documents", "receipt"]),
    "birikim": (["piggy bank", "coins stack", "saving money", "coins"],
                ["piggy bank", "piggy", "coins", "coin", "saving", "savings"]),
    "cuzdan": (["wallet money", "empty wallet", "salary"], ["wallet", "salary", "paycheck"]),
    "luks": (["luxury car", "luxury villa", "yacht", "private jet"],
             ["luxury", "mansion", "villa", "yacht", "jet", "sports car", "rich", "wealth", "millionaire", "billionaire"]),
    "emlak": (["house keys", "real estate", "house for sale", "apartment building"],
              ["house", "home", "real estate", "rent", "apartment", "mortgage", "keys"]),
    "kripto": (["bitcoin", "cryptocurrency"], ["bitcoin", "crypto", "cryptocurrency"]),
    "kurye_motor": (["motorcycle delivery", "delivery scooter", "food delivery", "delivery rider", "motorcycle rider", "scooter ride"],
                    ["motorcycle", "motorbike", "scooter", "courier", "rider", "moped"]),
    "paket_teslim": (["package delivery", "delivery man", "parcel delivery", "delivering package", "courier package", "delivery courier"],
                     ["delivery", "courier", "parcel", "package", "deliveryman", "doorstep"]),
    "benzin": (["gas station", "fuel pump", "refueling", "petrol pump", "fuel nozzle"],
               ["fuel", "petrol", "gas station", "refueling", "pump", "gasoline"]),
    "sigorta": (["insurance", "insurance documents", "signing documents", "insurance policy"],
                ["insurance", "policy", "documents", "signing", "paperwork"]),
    "eticaret": (["delivery boxes", "warehouse packages", "online store"],
                 ["delivery", "package", "packages", "warehouse", "dropshipping", "store"]),
}


# Ikinci tur aday aramalari (ilk turda az cikan konular)
EK_ARAMA = {
    "kredi_karti": ["credit card", "credit cards", "visa card", "mastercard", "card terminal", "paying card",
                    "contactless", "bank card"],
    "banka": ["bank", "bank office", "bank teller", "atm", "bank safe", "bank vault"],
    "is_toplantisi": ["handshake", "business people", "meeting room", "negotiation", "contract", "business partners",
                      "boardroom"],
    "ofis": ["office", "office worker", "businessman", "business office", "corporate", "working office"],
    "hesap_fatura": ["calculator", "bills", "invoice", "tax", "budget", "accounting"],
    "cuzdan": ["wallet", "empty wallet", "leather wallet"],
    "altin": ["gold", "gold bar", "gold coin", "gold jewelry"],
}


def kategoriler(arama):
    """Sahne aramasina uyan kategoriler (once en cok kelimeyle eslesen)."""
    q = " " + re.sub(r"[^a-z ]", " ", arama.lower()) + " "
    puan = []
    for kat, (_, anahtarlar) in KATEGORILER.items():
        p = sum(len(a.split()) for a in anahtarlar if f" {a} " in q)
        if p:
            puan.append((-p, kat))
    return [k for _, k in sorted(puan)]


def kutuphane():
    try:
        return json.load(open(KUTUPHANE, encoding="utf-8"))
    except Exception:
        return {}


def onayli_adaylar(aramalar):
    """Sahnenin aramalarina gore onayli gorsel kimlikleri (sirali, tekrarsiz). 'v123' video, 'f123' foto."""
    kut = kutuphane()
    sonuc = []
    for a in aramalar:
        for kat in kategoriler(a):
            for x in kut.get(kat, []):
                if x not in sonuc:
                    sonuc.append(x)
    return sonuc


# ------------------------------------------------------------- aday tablolari

def _anahtar():
    try:
        return open(os.path.join(KLASOR, "pixabay.txt"), encoding="utf-8-sig").read().strip()
    except Exception:
        return None


def _font(b):
    for y in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"]:
        if os.path.exists(y):
            return ImageFont.truetype(y, b)
    return ImageFont.load_default()


def _api(url, params):
    """Pixabay istegi: dakikalik sinira takilirsa bekleyip tekrar dener."""
    import time
    for _ in range(4):
        time.sleep(0.8)
        try:
            r = requests.get(url, params=params, timeout=30)
            if r.status_code == 429:
                time.sleep(30)
                continue
            return r.json().get("hits", [])
        except Exception:
            time.sleep(5)
    return []


def _resim(url, video=None):
    try:
        r = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0", "Referer": "https://pixabay.com/"})
        r.raise_for_status()
        return Image.open(io.BytesIO(r.content)).convert("RGB")
    except Exception:
        if not video:
            raise
    # kucuk resim inmediyse videodan kare al
    import subprocess, tempfile
    with tempfile.TemporaryDirectory() as t:
        mp4, jpg = os.path.join(t, "v.mp4"), os.path.join(t, "k.jpg")
        r = requests.get(video, timeout=60, headers={"User-Agent": "Mozilla/5.0", "Referer": "https://pixabay.com/"})
        open(mp4, "wb").write(r.content)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", mp4, "-frames:v", "1", jpg], check=True)
        return Image.open(jpg).convert("RGB")


def _uyar(arama, etiket):
    """Aramanin TUM kelimeleri etikette gecmeli (kok hali dahil)."""
    def kok(k):
        for ek in ("ies", "es", "s"):
            if k.endswith(ek) and len(k) - len(ek) >= 3:
                return k[:-len(ek)] + ("y" if ek == "ies" else "")
        return k
    et = {kok(t) for e in etiket.lower().split(",") for t in e.split()}
    kel = [kok(k) for k in arama.lower().split() if len(k) >= 3]
    return all(k in et for k in kel)


def aday(secilen=None):
    anahtar = _anahtar()
    if not anahtar:
        print("pixabay anahtari yok")
        return
    hedef = os.path.join(KLASOR, "kontrol", "sahne_aday")
    os.makedirs(hedef, exist_ok=True)
    for kat, (aramalar, _) in KATEGORILER.items():
        if secilen and kat not in secilen:
            continue
        liste, gorulen = [], set()
        ek = EK_ARAMA.get(kat) if secilen else None   # ikinci tur sadece kategori secilerek calistirilinca
        if ek:
            aramalar = ek
        for a in aramalar:      # hareketli videolar
            for sayfa in (1, 2, 3):
                hits = _api("https://pixabay.com/api/videos/", {
                    "key": anahtar, "q": a, "per_page": 50, "safesearch": "true", "video_type": "film",
                    "page": sayfa})
                for h in hits:
                    v = (h.get("videos") or {})
                    th = (v.get("medium") or {}).get("thumbnail") or (v.get("small") or {}).get("thumbnail")
                    if th and ("v%d" % h["id"]) not in gorulen and _uyar(a, h.get("tags", "")):
                        gorulen.add("v%d" % h["id"])
                        liste.append({"id": "v%d" % h["id"], "arama": a, "etiket": h.get("tags", ""), "resim": th,
                                      "video": ((v.get("tiny") or v.get("small") or v.get("medium") or {}).get("url")),
                                      "begeni": h.get("likes", 0) * 20 + h.get("downloads", 0)})
        # arama sirasi korunur (Pixabay alaka sirasi); her aramadan dengeli al
        videolar = []
        for a in aramalar:
            videolar += [x for x in liste if x["arama"] == a][:max(6, 40 // len(aramalar))]
        videolar = videolar[:40]
        fotolar = []
        for a in (aramalar if ek else aramalar[:2]):  # dikey fotograflar (videosu az konular icin)
            hits = _api("https://pixabay.com/api/", {
                "key": anahtar, "q": a, "per_page": 30, "safesearch": "true", "image_type": "photo",
                "orientation": "vertical", "min_width": 1000, "order": "popular"})
            for h in [h for h in hits if _uyar(a, h.get("tags", ""))][:(6 if ek else 4)]:
                if ("f%d" % h["id"]) not in gorulen:
                    gorulen.add("f%d" % h["id"])
                    fotolar.append({"id": "f%d" % h["id"], "arama": a, "etiket": h.get("tags", ""),
                                    "resim": h.get("webformatURL") or h.get("previewURL")})
        hepsi = videolar + fotolar[:(32 if ek else 8)]
        # tablo: 8 sutun, kare 240x240, numarali
        K = 240
        sutun = 8
        satir = max(1, (len(hepsi) + sutun - 1) // sutun)
        tablo = Image.new("RGB", (K * sutun, K * satir), (20, 20, 20))
        d = ImageDraw.Draw(tablo)
        for i, x in enumerate(hepsi):
            try:
                im = _resim(x["resim"], x.get("video"))
                o = max(K / im.width, K / im.height)
                im = im.resize((int(im.width * o) + 1, int(im.height * o) + 1))
                l, t = (im.width - K) // 2, (im.height - K) // 2
                tablo.paste(im.crop((l, t, l + K, t + K)), ((i % sutun) * K, (i // sutun) * K))
            except Exception:
                pass
            px, py = (i % sutun) * K, (i // sutun) * K
            d.rectangle([px, py, px + 62, py + 40], fill=(0, 0, 0))
            d.text((px + 5, py + 3), str(i), font=_font(32), fill=(255, 230, 0) if x["id"][0] == "v" else (0, 220, 255))
        tablo.save(os.path.join(hedef, f"{kat}.jpg"), quality=78)
        json.dump(hepsi, open(os.path.join(hedef, f"{kat}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        print(f"{kat}: {len(videolar)} video + {len(fotolar[:8])} foto")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "aday":
        sec = sys.argv[2].split(",") if len(sys.argv) > 2 and sys.argv[2] else None
        aday(sec)
    else:
        for t in ["credit card payment", "bank counter", "counting cash", "business deal", "stock market crash",
                  "supermarket shelves", "luxury car", "piggy bank"]:
            print(t, "->", kategoriler(t))
