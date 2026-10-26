"""Her video icin dikkat cekici kapak (1080x1920) uretir.
Metinde "kapak": "BİLDİĞİN ŞEY = *PARA*" (yildizli kelime sari) ve istege bagli "kapak_gorsel": [arama...] olabilir.
Kullanim: python kapak.py ornek   -> siradaki metinler icin kontrol/kapak_<kanal>_<id>.jpg"""
import json
import os
import random
import sys

import requests
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

KLASOR = os.path.dirname(os.path.abspath(__file__))
FONT_KLASOR = os.path.join(KLASOR, "fontlar")
G, Y = 1080, 1920
FONTLAR = {
    "Anton-Regular.ttf": "https://github.com/google/fonts/raw/main/ofl/anton/Anton-Regular.ttf",
}
SARI = (255, 212, 0)
BEYAZ = (255, 255, 255)
# Kanal kimligi: vurgu rengi, marka rozeti ve kapagin ton rengi
KIMLIK = {
    "finans": {"vurgu": (242, 192, 62), "rozet": (9, 17, 38), "rozet_yazi": (242, 192, 62), "ton": (4, 10, 30)},
    "money": {"vurgu": (62, 226, 126), "rozet": (8, 10, 9), "rozet_yazi": (62, 226, 126), "ton": (0, 0, 0)},
}
MARKA = {"finans": "MGO FİNANS", "money": "MGO MONEY"}


def mesaj(y):
    print(("::notice::" if os.environ.get("GITHUB_ACTIONS") else "") + ">> KAPAK " + y, flush=True)


def font(boyut):
    os.makedirs(FONT_KLASOR, exist_ok=True)
    yol = os.path.join(FONT_KLASOR, "Anton-Regular.ttf")
    if not os.path.exists(yol) or os.path.getsize(yol) < 10000:
        try:
            r = requests.get(FONTLAR["Anton-Regular.ttf"], timeout=60)
            if r.ok and len(r.content) > 10000:
                open(yol, "wb").write(r.content)
        except Exception:
            pass
    for aday in (yol, "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", r"C:\Windows\Fonts\impact.ttf",
                 r"C:\Windows\Fonts\arialbd.ttf"):
        if os.path.exists(aday) and os.path.getsize(aday) > 10000:
            return ImageFont.truetype(aday, boyut)
    return ImageFont.load_default()


def _buyuk(s, kanal="finans"):
    if kanal == "finans":
        s = s.replace("i", "İ").replace("ı", "I")
    return s.upper()


KAPAK_YASAK = {"shirtless", "naked", "nude", "bare", "chest", "sexy", "erotic", "underwear", "lingerie", "bikini",
               "swimsuit", "body", "muscle", "fitness", "model", "fashion", "stress", "stressed", "headache", "tired",
               "sad", "depression", "crying", "angry", "frustrated", "worried", "problem", "night", "dark", "darkness",
               "halloween", "costume", "blood", "gun", "weapon", "smoking", "alcohol", "beer", "wine", "drunk"}


KAPAK_KONU_DISI = {"cent", "cents", "rupee", "yen", "pound", "poland", "polish", "grosz", "groszy", "pln", "zloty", "ruble", "dinar", "yuan", "baht", "peso", "lantern", "lanterns", "lamp", "ornament", "ornaments", "decoration", "decorations",
                   "festival", "christmas", "wedding", "livestock", "sheep", "lamb", "goat", "cow", "cattle",
                   "horse", "farm", "pasture", "meadow", "grass", "animal", "animals", "pet", "dog", "cat",
                   "bird", "fish", "insect", "butterfly", "flower", "flowers", "garden", "forest", "mountain",
                   "waterfall", "beach", "sunset", "baby", "child", "children", "kids", "food", "cooking",
                   "kitchen", "pizza", "burger", "coffee", "candle", "fireworks", "party", "celebration",
                   "yoga", "gym", "lake", "river", "riverbank", "lakeside", "shore", "sea", "ocean", "water", "pond", "nature", "landscape", "scenery", "tree", "trees", "wood", "woods", "field", "countryside", "rural", "wildlife", "plant", "leaf", "moss", "fog", "mist", "wax", "flame", "fire", "silhouette", "sunrise", "island", "valley", "hill", "mountains", "autumn", "rain", "storm", "poker", "casino", "gambling", "gamble", "playing", "dice", "tarot", "joker", "ace", "game", "games", "lottery", "jackpot", "slot", "roulette", "temple", "mosque", "church", "buddha", "religion", "tradition"}
_DOLGU = {"a", "an", "the", "of", "and", "on", "in", "with", "close", "up", "for", "to"}
INSAN_ETIKETLERI = {"woman", "women", "girl", "man", "men", "boy", "people", "person", "portrait", "model", "face",
                    "smile", "smiling", "happy", "lady", "female", "male", "couple", "family", "student", "teenager",
                    "child", "kid", "kids", "young", "adult", "beautiful", "pretty", "fashion", "lifestyle"}
INSAN_ISTENDI = {"businessman", "businessmen", "businesswoman", "people", "person", "man", "woman", "worker", "workers",
                 "team", "handshake", "cashier", "employee", "customer", "trader", "banker", "meeting", "thinking",
                 "shoppers", "hand", "hands", "holding", "paying", "counting", "typing", "signing",
                 "office", "business", "boardroom", "corporate", "deal", "agreement", "negotiation", "working",
                 "teamwork", "partners", "executive", "manager", "colleagues", "discussion", "conference",
                 "presentation", "interview", "contract", "teller", "clerk", "agent"}


def _kok(k):
    for ek in ("ies", "es", "s"):
        if k.endswith(ek) and len(k) - len(ek) >= 3:
            return k[:-len(ek)] + ("y" if ek == "ies" else "")
    return k


FINANS_ETIKETLERI = {"money", "cash", "bank", "banking", "banknote", "banknotes", "card", "credit", "debit", "payment", "pay", "paying",
    "business", "businessman", "businessmen", "businesswoman", "office", "finance", "financial", "economy", "economic", "coin", "coins", "currency", "dollar", "dollars",
    "euro", "gold", "bullion", "stock", "stocks", "market", "chart", "graph", "trading", "trader", "invest", "investment", "investing", "investor",
    "price", "prices", "shopping", "supermarket", "grocery", "cashier", "calculator", "calculate", "contract", "deal", "handshake",
    "meeting", "corporate", "skyscraper", "skyscrapers", "wallet", "salary", "income", "tax", "taxes",
    "loan", "debt", "savings", "saving", "atm", "exchange", "wealth", "profit", "inflation", "budget", "accounting", "invoice",
    "receipt", "terminal", "checkout", "documents", "paperwork", "signing"}


def finans_etiketi_var(etiketler):
    # SIKI: finans kelimesi yuklenenin yazdigi ILK 4 etikette olmali (sonda gecen "money" yetmez)
    k = {x for e in etiketler.lower().split(",")[:4] for x in e.split()}
    k |= {_kok(x) for x in k}
    return bool(k & FINANS_ETIKETLERI)


def _konu_uyar(arama, h):
    """Gorselin etiketleri aramayla TAM KELIME olarak uyusmali; konu disi etiket varsa reddedilir."""
    if not finans_etiketi_var(h.get("tags", "")):
        return False
    etiket = {_kok(k.strip()) for e in h.get("tags", "").lower().split(",") for k in e.split()}
    sorgu = {_kok(k) for k in arama.lower().split()}
    if (etiket & {_kok(x) for x in KAPAK_KONU_DISI}) - sorgu:
        return False
    kel = [_kok(k) for k in arama.lower().split() if k not in _DOLGU and len(k) >= 3]
    if not kel:
        return True
    eslesen = sum(1 for k in kel if k in etiket)
    if eslesen < len(kel):          # SIKI: aramadaki TUM kelimeler etikette olmali
        return False
    # aramada insan istenmediyse insan agirlikli fotograf kapak olmaz (konu disi "kirmizi kazakli kadin" vb.)
    if not (set(arama.lower().split()) & INSAN_ISTENDI) and (etiket & INSAN_ETIKETLERI):
        return False
    return True


def _ilk_etikette(arama, h, n=5):
    kel = [_kok(k) for k in arama.lower().split() if k not in _DOLGU and len(k) >= 3]
    ilk = {_kok(t) for e in h.get("tags", "").lower().split(",")[:n] for t in e.split()}
    return bool(kel) and all(k in ilk for k in kel)


def _uygun(h):
    etiket = {k.strip() for e in h.get("tags", "").lower().split(",") for k in e.split()}
    return not (etiket & KAPAK_YASAK)


def _anahtar():
    try:
        return open(os.path.join(KLASOR, "pixabay.txt"), encoding="utf-8-sig").read().strip()
    except Exception:
        return None


def pixabay_id_foto(foto_id, hedef):
    """Onayli kapak kutuphanesinden (kapak_kutuphane.json) ya da dogrudan Pixabay id ile fotograf."""
    try:
        cevap = requests.get("https://pixabay.com/api/", params={"key": _anahtar(), "id": str(foto_id)},
                             timeout=30)
        h = cevap.json()["hits"][0]
        r = requests.get(h.get("largeImageURL") or h["webformatURL"], timeout=60)
        if r.ok:
            open(hedef, "wb").write(r.content)
            mesaj(f"onayli fotograf kullanildi ({foto_id})")
            return hedef
        mesaj(f"onayli fotograf indirilemedi ({foto_id}): {r.status_code}")
    except Exception as e:
        mesaj(f"onayli fotograf alinamadi ({foto_id}): {e} {locals().get('cevap') and cevap.text[:150]}")
    return None


def adaylar(aramalar, adet=4):
    """Kapak icin aday fotograflar: numarali bir tablo (kontrol/kapak_adaylari.jpg) + liste."""
    liste = []
    for a in aramalar:
        try:
            hits = requests.get("https://pixabay.com/api/", params={
                "key": _anahtar(), "q": a, "image_type": "photo", "safesearch": "true", "min_width": 1200,
                "per_page": 20, "order": "popular"}, timeout=30).json().get("hits", [])
        except Exception:
            hits = []
        for h in [h for h in hits if _uygun(h)][:adet]:
            liste.append({"arama": a, "id": h["id"], "url": h["webformatURL"]})
    kutular = []
    for i, x in enumerate(liste):
        try:
            im = Image.open(__import__("io").BytesIO(requests.get(x["url"], timeout=30).content)).convert("RGB")
            o = max(270 / im.width, 480 / im.height)
            im = im.resize((int(im.width * o) + 1, int(im.height * o) + 1))
            l, t = (im.width - 270) // 2, (im.height - 480) // 2
            im = im.crop((l, t, l + 270, t + 480))
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 70, 50], fill=(0, 0, 0))
            d.text((8, 6), str(i), font=font(40), fill=(255, 255, 0))
            kutular.append(im)
        except Exception:
            kutular.append(Image.new("RGB", (270, 480)))
    sutun = 8
    satir = (len(kutular) + sutun - 1) // sutun
    tablo = Image.new("RGB", (270 * sutun, 480 * max(1, satir)))
    for i, k in enumerate(kutular):
        tablo.paste(k, ((i % sutun) * 270, (i // sutun) * 480))
    os.makedirs(os.path.join(KLASOR, "kontrol"), exist_ok=True)
    tablo.save(os.path.join(KLASOR, "kontrol", "kapak_adaylari.jpg"), quality=80)
    json.dump(liste, open(os.path.join(KLASOR, "kontrol", "kapak_adaylari.json"), "w"), indent=1)
    mesaj(f"{len(liste)} aday hazir")


def _puan(yol):
    """Parlak, canli ve net fotograflar one cikar (karanlik kapak istemiyoruz)."""
    from PIL import ImageStat
    im = Image.open(yol).convert("RGB")
    im.thumbnail((300, 300))
    parlak = ImageStat.Stat(im.convert("L")).mean[0]
    doy = ImageStat.Stat(im.convert("HSV")).mean[1]
    if parlak < 85 or parlak > 215:
        return -1
    return doy + min(parlak, 170) * 0.6


_kapak_id = {}


def _kapak_kullanildi(foto_id):
    yol = os.path.join(KLASOR, "kullanilan_kapaklar.json")
    try:
        k = set(json.load(open(yol, encoding="utf-8")))
    except Exception:
        k = set()
    k.add(foto_id)
    json.dump(sorted(k), open(yol, "w", encoding="utf-8"))


def pixabay_foto(aramalar, hedef):
    try:
        anahtar = open(os.path.join(KLASOR, "pixabay.txt"), encoding="utf-8-sig").read().strip()
    except Exception:
        return None
    adaylar = []
    for arama in aramalar:
        for yon in ("vertical", "all"):
            try:
                hits = requests.get("https://pixabay.com/api/", params={
                    "key": anahtar, "q": arama, "image_type": "photo", "orientation": yon, "safesearch": "true",
                    "min_width": 1000, "per_page": 20, "order": "popular"}, timeout=30).json().get("hits", [])
            except Exception:
                hits = []
            try:
                kotu = set(json.load(open(os.path.join(KLASOR, "kotu_gorseller.json"), encoding="utf-8")))
            except Exception:
                kotu = set()
            try:
                eski_kapak = set(json.load(open(os.path.join(KLASOR, "kullanilan_kapaklar.json"), encoding="utf-8")))
            except Exception:
                eski_kapak = set()
            yeniler = [h for h in hits if h["id"] not in eski_kapak]
            hits = [h for h in (yeniler or hits) if _uygun(h) and _konu_uyar(arama, h) and h["id"] not in kotu]
            hits.sort(key=lambda h: not _ilk_etikette(arama, h))   # arama kelimeleri ilk etiketlerde olanlar once
            ust = hits[:8]
            random.shuffle(ust)
            for h in ust[:3]:
                try:
                    r = requests.get(h.get("largeImageURL") or h["webformatURL"], timeout=60)
                    if r.ok:
                        yol = f"{hedef}.{len(adaylar)}.jpg"
                        open(yol, "wb").write(r.content)
                        adaylar.append((_puan(yol) + (60 if _ilk_etikette(arama, h) else 0), yol))
                        _kapak_id[yol] = h["id"]
                except Exception:
                    pass
            if hits:
                break
        if len(adaylar) >= 6:
            break
    if not adaylar:
        return None
    en_iyi = max(adaylar)[1]
    if en_iyi in _kapak_id:
        _kapak_kullanildi(_kapak_id[en_iyi])
    os.replace(en_iyi, hedef)
    for _, y in adaylar:
        if os.path.exists(y):
            os.remove(y)
    return hedef


def tarz(kanal):
    """kapak_ayar.json: {"finans": "luks"|"konu", "money": "luks"|"konu"} (buyume yoneticisi degistirir)"""
    try:
        return json.load(open(os.path.join(KLASOR, "kapak_ayar.json"), encoding="utf-8")).get(kanal)
    except Exception:
        return "luks" if kanal == "finans" else "konu"


def varsayilan_gorsel(kanal):
    """Metinde kapak gorseli yoksa konuya notr, finans temali aramalar."""
    return ["stock market chart screen", "gold bars", "money counting", "trader screens charts", "businessman suit", "bank building", "luxury house", "luxury car"]


def _satirlara_bol(kelimeler, f, genislik, ciz):
    satirlar, satir = [], []
    for k in kelimeler:
        dene = satir + [k]
        if satir and ciz.textlength(" ".join(w for w, _ in dene), font=f) > genislik:
            satirlar.append(satir)
            satir = [k]
        else:
            satir = dene
    if satir:
        satirlar.append(satir)
    return satirlar


def kapak_yap(kanal, metin, cikis, foto=None):
    yazi = metin.get("kapak") or metin.get("baslik", "").replace("#shorts", "").replace("#Shorts", "").strip()
    kim = KIMLIK[kanal]
    if not foto and metin.get("kapak_dosya") and os.path.exists(os.path.join(KLASOR, metin["kapak_dosya"])):
        foto = os.path.join(KLASOR, metin["kapak_dosya"])
    if not foto and metin.get("kapak_foto"):
        foto = pixabay_id_foto(metin["kapak_foto"], os.path.join(KLASOR, "gecici_kapak.jpg"))
    if not foto:
        aramalar = list(metin.get("kapak_gorsel") or [])
        if not aramalar:
            aramalar = varsayilan_gorsel(kanal)
            for s in metin.get("sahneler", []):
                aramalar += s.get("gorsel", [])[:1]
        foto = pixabay_foto(aramalar[:4], os.path.join(KLASOR, "gecici_kapak.jpg")) if aramalar else None
    # Arka plan
    if foto and os.path.exists(foto):
        arka = Image.open(foto).convert("RGB")
        o = max(G / arka.width, Y / arka.height)
        arka = arka.resize((int(arka.width * o) + 1, int(arka.height * o) + 1), Image.LANCZOS)
        x, y = (arka.width - G) // 2, (arka.height - Y) // 2
        arka = arka.crop((x, y, x + G, y + Y))
        arka = ImageEnhance.Color(arka).enhance(1.3)
        arka = ImageEnhance.Contrast(arka).enhance(1.1)
    else:
        arka = Image.new("RGB", (G, Y), tuple(min(255, c * 4 + 18) for c in kim["ton"]))
    # Okunurluk icin ust kisimda koyulasan gecis
    golge = Image.new("L", (G, Y), 0)
    gc = ImageDraw.Draw(golge)
    for yy in range(Y):
        if yy < 1150:
            a = int(175 * (1 - yy / 1150) ** 0.8) + 30
        elif yy > 1500:
            a = int(140 * (yy - 1500) / 420)
        else:
            a = 30
        gc.line([(0, yy), (G, yy)], fill=a)
    arka = Image.composite(Image.new("RGB", (G, Y), kim["ton"]), arka, golge)
    ciz = ImageDraw.Draw(arka)

    # Marka etiketi
    f_marka = font(46)
    m = MARKA[kanal]
    mg = ciz.textlength(m, font=f_marka)
    ciz.rounded_rectangle([(G - mg) / 2 - 28, 150, (G + mg) / 2 + 28, 222], 36, fill=kim["rozet"],
                          outline=kim["vurgu"], width=4)
    ciz.text((G / 2, 186), m, font=f_marka, fill=kim["rozet_yazi"], anchor="mm")

    # Ana yazi: *kelime* sari
    parcalar = []
    for i, p in enumerate(yazi.split("*")):
        for w in p.split():
            parcalar.append((_buyuk(w, kanal), i % 2 == 1))
    boyut = 190
    while boyut > 90:
        f = font(boyut)
        satirlar = _satirlara_bol(parcalar, f, 940, ciz)
        if len(satirlar) <= 4 and all(ciz.textlength(" ".join(w for w, _ in s), font=f) <= 980 for s in satirlar):
            break
        boyut -= 8
    f = font(boyut)
    satir_y = int(boyut * 1.08)
    toplam = satir_y * len(satirlar)

    ust = 330  # yazi ustte; fotograftaki ana konu altta gorunsun

    # Yazi golgesi
    golge_kat = Image.new("RGBA", (G, Y), (0, 0, 0, 0))
    gk = ImageDraw.Draw(golge_kat)
    yy = ust
    for s in satirlar:
        cizgi = " ".join(w for w, _ in s)
        gk.text((G / 2 + 8, yy + 10), cizgi, font=f, fill=(0, 0, 0, 200), anchor="ma")
        yy += satir_y
    golge_kat = golge_kat.filter(ImageFilter.GaussianBlur(10))
    arka = Image.alpha_composite(arka.convert("RGBA"), golge_kat).convert("RGB")
    ciz = ImageDraw.Draw(arka)
    yy = ust
    bosluk = ciz.textlength(" ", font=f)
    for s in satirlar:
        gen = sum(ciz.textlength(w, font=f) for w, _ in s) + bosluk * (len(s) - 1)
        x = (G - gen) / 2
        for w, vurgu in s:
            ciz.text((x, yy), w, font=f, fill=kim['vurgu'] if vurgu else BEYAZ, stroke_width=max(6, boyut // 18),
                     stroke_fill=(0, 0, 0))
            x += ciz.textlength(w, font=f) + bosluk
        yy += satir_y
    arka.save(cikis, "JPEG", quality=92)
    return cikis


def ornek():
    metinler = json.load(open(os.path.join(KLASOR, "metinler.json"), encoding="utf-8"))
    os.makedirs(os.path.join(KLASOR, "kontrol"), exist_ok=True)
    for kanal in ("finans", "money"):
        for m in [x for x in metinler if x.get("kanal") == kanal and not x.get("yapildi")][:3]:
            yol = os.path.join(KLASOR, "kontrol", f"kapak_{kanal}_{m['id']}.jpg")
            kapak_yap(kanal, m, yol)
            mesaj(f"kapak hazir: {yol}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "aday":
        adaylar([a.strip() for a in os.environ.get("ARAMALAR", "").split(",") if a.strip()])
    else:
        ornek()
