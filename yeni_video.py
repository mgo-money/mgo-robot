# MGO "v2" video bicimi: animasyonlu abone kutusu, kaynak kartlari, sayac, takvim, kisi karti, ses efektleri,
# uretilmis hareketli muzik, konuya uygun Commons/Pixabay/ozel gorseller ve kapak.
# Sadece metinler.json'da "format": "v2" olan videolar bu yoldan gecer; eskiler aynen eskisi gibi calisir.
#
# Sahne alanlari:  konusma (zorunlu), ozel: ["ozel/x.jpg"], ck: [Commons aramalari], ara: [Pixabay aramalari],
#                  fx: [ {"tip":..., "an":"konusmada gecen ifade", "ofs":sn, "sure":sn, ...} ]
# fx tipleri: yazi, sayac, kaynak, balon, takvim, kisi, cember, ok, sarsinti, konfeti, yorum
# Ust duzey: "kapak": {"satirlar":[..], "foto":"ozel/x.jpg" ya da {"ck":"arama"}, "logo":"File:...svg"}
import html
import json
import os
import re
import subprocess
import sys
import wave

import numpy as np
import requests
from PIL import Image, ImageDraw

KLASOR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KLASOR)
import efektler as E
try:
    import cizim_lib as CL
except Exception as _ex:      # cizim kutuphanesi yuklenemezse video yine stok goruntuyle uretilir
    CL = None
    print(f'UYARI: cizim kutuphanesi yuklenemedi: {_ex}')          # noqa: E402
import muzik_uret             # noqa: E402

UA = {"User-Agent": "MGOFinans/1.0 (https://github.com/mgo-money/mgo-robot)"}
YASAK_KELIME = re.compile(r"person|people|woman|women|man\b|men\b|girl|boy|portrait|selfie|crowd|queue|customer|"
                          r"visitor|ceo|model\b|child|family|lady|guy|jobs|cook|wozniak|musk|huang|buffett", re.I)
LISANSLAR = []
MIN_PARLAK = [0]        # metinde "en_az_parlaklik": N -> bu videoda N altindaki (karanlik) zemin klipleri elenir
BANLI_KLIP = set()      # metinde "yasak_klip": [id,...] ile bu videoda kullanilmayacak Pixabay klipleri


def mesaj(x):
    print(x, flush=True)


# ---------------------------------------------------------------- Wikimedia Commons

def pixabay_kapak_foto(sorgu, cikis):
    """Kapak icin Pixabay fotografi: aramadaki tum kelimeler etikette olmali (konu disi foto cikmasin)."""
    import robot as R
    anahtar = R.pixabay_anahtari() or os.environ.get("PIXABAY_API_KEY")
    if not anahtar:
        return None
    yasak = {"child", "children", "kid", "kids", "baby", "boy", "girl", "casino", "gambling", "poker", "lottery"}
    adaylar = []
    for h in R._pixabay_ara("foto", sorgu, anahtar):
        et = h.get("tags", "")
        kel = {t.strip() for t in et.lower().replace(",", " ").split()}
        if kel & yasak or not R.etiket_uyar(sorgu, et):
            continue
        adaylar.append(h)
    adaylar.sort(key=lambda h: -(h.get("downloads", 0) + 20 * h.get("likes", 0)))
    for h in adaylar[:5]:
        u = h.get("largeImageURL") or h.get("webformatURL")
        try:
            r = requests.get(u, timeout=60)
            if r.status_code == 200 and len(r.content) > 20000:
                with open(cikis, "wb") as f:
                    f.write(r.content)
                return cikis
        except Exception:
            continue
    return None


def commons_foto(sorgu, cikis, kullanilan):
    """Acik lisansli, icinde kisi gecmeyen ilk fotografi indirir. Yol ya da None."""
    try:
        p = {"action": "query", "generator": "search", "gsrnamespace": 6, "gsrsearch": sorgu + " filetype:bitmap",
             "gsrlimit": 30, "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime", "iiurlwidth": 1500,
             "format": "json"}
        r = requests.get("https://commons.wikimedia.org/w/api.php", params=p, timeout=30, headers=UA)
        sayfalar = sorted((r.json().get("query") or {}).get("pages", {}).values(), key=lambda s: s.get("index", 99))
        for s in sayfalar:
            bilgi = (s.get("imageinfo") or [{}])[0]
            ad = s.get("title", "")
            if ad in kullanilan or bilgi.get("mime") != "image/jpeg" or bilgi.get("width", 0) < 1200:
                continue
            meta = bilgi.get("extmetadata", {})
            aciklama = re.sub(r"<[^>]+>", "", html.unescape(meta.get("ImageDescription", {}).get("value") or ""))
            if YASAK_KELIME.search(ad) or YASAK_KELIME.search(aciklama[:300]):
                continue
            lisans = meta.get("LicenseShortName", {}).get("value") or ""
            if not re.search(r"CC0|Public domain|CC BY", lisans, re.I) or re.search(r"\bND\b|\bNC\b", lisans):
                continue
            sanatci = re.sub(r"<[^>]+>", "", html.unescape(meta.get("Artist", {}).get("value") or "")).strip()
            d = requests.get(bilgi.get("thumburl") or bilgi.get("url"), timeout=60, headers=UA)
            if d.status_code != 200:
                continue
            with open(cikis, "wb") as f:
                f.write(d.content)
            kullanilan.add(ad)
            LISANSLAR.append(f"{ad.replace('File:', '')} - {sanatci[:60] or 'bilinmiyor'} - {lisans} - Wikimedia Commons")
            return cikis
    except Exception as e:
        mesaj(f"   Commons hatasi: {str(e)[:120]}")
    return None


def commons_dosya(baslik, genislik, cikis):
    try:
        p = {"action": "query", "titles": baslik, "prop": "imageinfo", "iiprop": "url", "iiurlwidth": genislik, "format": "json"}
        r = requests.get("https://commons.wikimedia.org/w/api.php", params=p, timeout=30, headers=UA)
        for s in (r.json().get("query") or {}).get("pages", {}).values():
            bilgi = (s.get("imageinfo") or [{}])[0]
            d = requests.get(bilgi.get("thumburl") or bilgi.get("url"), timeout=60, headers=UA)
            if d.status_code == 200:
                with open(cikis, "wb") as f:
                    f.write(d.content)
                return cikis
    except Exception as e:
        mesaj(f"   Commons dosya hatasi: {str(e)[:120]}")
    return None


# ---------------------------------------------------------------- kapak

def _satir_sigdir(d, metin, en, ust=200, alt=70):
    for b in range(ust, alt, -6):
        f = E.anton(b)
        bb = d.textbbox((0, 0), metin, font=f, stroke_width=9)
        if bb[2] - bb[0] <= en:
            return f, bb
    f = E.anton(alt)
    return f, d.textbbox((0, 0), metin, font=f, stroke_width=9)


_FINANS_ETIKET = {"gold", "coin", "coins", "money", "dollar", "dollars", "cash", "bank", "banking", "banknote", "banknotes", "currency",
                  "stock", "stocks", "trading", "trader", "finance", "financial", "chart", "exchange", "investment", "invest", "bitcoin",
                  "crypto", "cryptocurrency", "bullion", "bar", "bars", "economy", "market", "business", "savings", "wealth", "euro", "price", "graph"}
_ALAKASIZ_ETIKET = {"sea", "ocean", "water", "pier", "beach", "sunset", "sunrise", "glass", "drink", "wave", "waves", "nature", "sky", "landscape",
                    "river", "lake", "boat", "ship", "dock", "harbor", "harbour", "mountain", "forest", "flower", "food", "coffee", "tea",
                    "wine", "beer", "pour", "pouring", "liquid", "kitchen", "animal", "cat", "dog", "city", "traffic", "road", "car", "fire",
                    "candle", "jewelry", "ring", "necklace", "wedding", "fashion", "wallpaper", "background", "abstract", "particles", "bokeh"}


_KONU_ETIKET = {"bitcoin", "gold", "dollar", "dollars", "banknote", "banknotes", "stock", "stocks", "trading", "trader", "chart", "graph",
                "candlestick", "crypto", "cryptocurrency", "bullion", "forex", "finance", "financial", "investment", "currency", "cash"}


_ALAKASIZ_UZUN = {"sea", "ocean", "pier", "beach", "wave", "waves", "nature", "landscape", "river", "lake", "boat", "ship", "dock", "harbor",
                  "harbour", "mountain", "forest", "flower", "fire", "candle", "jewelry", "ring", "necklace", "wedding", "fashion",
                  "wallpaper", "abstract", "particles", "bokeh", "wine", "beer", "pour", "pouring", "liquid",
                  "bird", "birds", "vulture", "eagle", "duck", "ducks", "animal", "animals", "wildlife", "feather", "feathers", "owl", "fish", "pet",
                  "poker", "casino", "gambling", "playing", "game", "games", "dog", "cat", "food", "meat", "steak", "bacon", "fan", "garden", "plant", "plants", "leaf", "leaves", "grass", "water", "hands", "washing"}


_PARA_UZUN = {"money", "cash", "coin", "coins", "banknote", "banknotes", "bank", "banking", "finance", "financial", "currency", "dollar", "dollars",
              "euro", "wallet", "credit", "card", "cards", "calculator", "savings", "saving", "investment", "invest", "investing", "stock", "stocks",
              "economy", "economic", "price", "prices", "shopping", "supermarket", "grocery", "receipt", "bill", "bills", "payment", "payments", "pay",
              "salary", "income", "debt", "loan", "piggy", "atm", "accounting", "tax", "budget", "graph", "chart", "inflation", "rich", "wealth",
              "profit", "trading", "trader", "exchange", "gold", "mortgage", "rent", "invoice"}


def _finans_klip_mi(etiketler):
    """Mustafa 2026-11-21: yalniz bitcoin/altin/dolar/borsa/grafik klipleri. Ilk 4 etiketten en az 2'si konu etiketi, alakasiz etiket hic olmayacak."""
    liste = [x.strip() for x in etiketler.lower().split(",") if x.strip()]
    ilk = {w for e in liste[:4] for w in e.split()}
    tum = {w for e in liste for w in e.split()}
    return len(ilk & _KONU_ETIKET) >= 2 and not (tum & _ALAKASIZ_ETIKET)


def serbest_video(R, aramalar, bu_videoda, genis=False):
    """Pixabay'dan hareketli video: finans suzgeci OLMADAN (stadyum, futbol, para...). Etiketler aramayla tam eslesmeli."""
    anahtar = R.pixabay_anahtari()
    if not anahtar:
        return None
    onbellek = os.path.join(R.GECICI_KLASOR, "pixabay")
    os.makedirs(onbellek, exist_ok=True)
    yasak = {"kid", "kids", "child", "children", "baby", "toddler", "girl", "boy",
             "man", "men", "businessman", "businesswoman", "happy", "smile", "smiling",
             "celebrate", "celebration", "celebrating", "winner", "success", "successful", "excited", "cheering", "joy", "joyful",
             "victory", "party", "money rain", "throwing", "throw"}
    if genis:   # uzun video: insan/duygu etiketleri serbest, alakasiz dogal manzara hala yasak
        yasak = {"kid", "kids", "child", "children", "baby", "toddler", "girl", "boy", "party", "money rain", "throwing", "throw", "celebrate", "celebration", "celebrating", "cheering"}
    kayit_yol = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kullanilan_serbest.json")
    try:
        kayit = json.load(open(kayit_yol))
    except Exception:
        kayit = {}
    for q in aramalar:
        hl = [h for h in R._pixabay_ara("video", q, anahtar)
              if R.etiket_uyar(q, h.get("tags", "")) and h["id"] not in R._KOTU_VIDEOLAR and h["id"] not in bu_videoda and h["id"] not in BANLI_KLIP
              and not ({t.strip() for t in h.get("tags", "").lower().replace(",", " ").split()} & yasak)]
        if genis:
            hl = [h for h in hl if (lambda t, ilk: not (t & _ALAKASIZ_UZUN) and bool(ilk & _PARA_UZUN))({w for e in h.get("tags", "").lower().split(",") for w in e.split()}, {w for e in h.get("tags", "").lower().split(",")[:4] for w in e.split()})]   # klip etiketinde para/finans/alisveris kelimesi sart; yoksa yedek zemin
        else:
            hl = [h for h in hl if _finans_klip_mi(h.get("tags", ""))]   # Mustafa 2026-11-21: alakasiz (iskele, deniz, bardak) klip yerine duz zemin
        hl.sort(key=lambda h: (kayit.get(str(h["id"]), 0), -(h.get("downloads", 0) + 20 * h.get("likes", 0))))  # az kullanilan once: ayni klip her videoda cikmasin
        for h in hl[:6]:
            secim = None
            for boy in ("large", "medium", "small"):
                v = (h.get("videos") or {}).get(boy) or {}
                if v.get("url") and 0 < v.get("size", 0) < 40_000_000:
                    secim = v
                    break
            if not secim:
                continue
            yol = os.path.join(onbellek, f"{h['id']}.mp4")
            try:
                if not R._indir(secim["url"], yol):
                    continue
                pk = R.video_parlakligi(yol)
                if pk is not None and pk < max(R.EN_AZ_PARLAKLIK, MIN_PARLAK[0]):
                    R._KOTU_VIDEOLAR.add(h["id"])
                    continue
                bu_videoda.add(h["id"])
                R.mesaj(f"   zemin klip: {q!r} -> id {h['id']} | {h.get('tags', '')[:100]}")
                kayit[str(h["id"])] = kayit.get(str(h["id"]), 0) + 1
                try:
                    json.dump(kayit, open(kayit_yol, "w"))
                except Exception:
                    pass
                return yol
            except Exception as ex:
                R.mesaj(f"   serbest video hatasi {h['id']}: {str(ex)[:80]}")
    return None


def kapak_ciz(R, metin, gecici):
    G, Y = R.G, R.Y
    ayar = metin.get("kapak") or {}
    if ayar.get("hazir"):   # kapak hazir gelmis (Mustafa'nin kendi kapagi): yazi/rozet eklemeden aynen kullan
        return Image.open(os.path.join(KLASOR, ayar["hazir"])).convert("RGBA").resize((G, Y), Image.LANCZOS)
    satirlar = ayar.get("satirlar")
    if not satirlar:
        kel = metin["baslik"].replace("#shorts", "").strip().upper().split()
        n = 3 if len(kel) > 5 else 2
        adim = -(-len(kel) // n)
        satirlar = [" ".join(kel[i:i + adim]) for i in range(0, len(kel), adim)]
    zemin = (8, 12, 26, 255)
    k = Image.new("RGBA", (G, Y), zemin)
    # ORTA DUZEN (varsayilan, Mustafa karari 2026-11-07): foto ustte net ve parlak, yazi ortada/alt-ortada, resmin ustunu kapatmaz
    merkez = ayar.get("yazi_merkez")   # yazi blogunun orta noktasi (px): tam boy foto, hafif koyu bant, yazi fotonun ustunde
    orta = not ayar.get("alt") and ayar.get("yazi_y") is None and ayar.get("duzen") != "eski" and merkez is None
    ORTA_H = 900
    foto = ayar.get("foto")
    yol = None
    if isinstance(foto, str):
        yol = os.path.join(KLASOR, foto)
    elif isinstance(foto, dict) and foto.get("pb"):
        yol = None
        for _q in (foto["pb"] if isinstance(foto["pb"], list) else [foto["pb"]]):
            yol = pixabay_kapak_foto(_q, os.path.join(gecici, "kapak_foto.jpg"))
            if yol:
                break
    elif isinstance(foto, dict) and foto.get("ck"):
        yol = commons_foto(foto["ck"], os.path.join(gecici, "kapak_foto.jpg"), set())
    if yol and os.path.exists(yol):
        try:
            f = Image.open(yol).convert("RGB")
            if orta:
                o = max(G / f.width, ORTA_H / f.height)
                f = f.resize((int(f.width * o) + 1, int(f.height * o) + 1))
                x, y = (f.width - G) // 2, max(0, int((f.height - ORTA_H) * 0.35))   # konu genelde ustte/ortada: biraz yukari odakla
                k.alpha_composite(f.crop((x, y, x + G, y + ORTA_H)).convert("RGBA"), (0, 0))
            else:
                o = max(G / f.width, Y / f.height)
                f = f.resize((int(f.width * o) + 1, int(f.height * o) + 1))
                x, y = (f.width - G) // 2, (f.height - Y) // 2
                if ayar.get("odak") is not None:   # konu (yuz) yatayda bu oranda: 0 = sol, 1 = sag
                    x = int(min(max(f.width * float(ayar["odak"]) - G / 2, 0), f.width - G))
                f = f.crop((x, y, x + G, y + Y)).convert("RGBA")
                k = Image.blend(f, Image.new("RGBA", (G, Y), zemin), float(ayar.get("karisim", 0.5)))
        except Exception as e:
            mesaj(f"   kapak foto hatasi: {e}")
    gr = Image.new("RGBA", (G, Y), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gr)
    for i in range(Y):
        if merkez is not None:                   # foto net kalir; yalniz yazinin arkasinda hafif, yumusak koyu bant
            a = int(float(ayar.get("karartma", 70)) * min(1.0, max(0.0, 1 - abs(i - merkez) / 560) * 1.9))   # genis, yumusak koyu bant: yazi fotoyla karismasin
            gd.line([(0, i), (G, i)], fill=(5, 8, 20, min(255, a)))
            continue
        if orta:                                 # fotodan koyu zemine yumusak gecis; yazi bu gecisin altinda
            a = int(255 * min(1.0, max(0.0, (i - (ORTA_H - 420)) / 440)))
            gd.line([(0, i), (G, i)], fill=(zemin[0], zemin[1], zemin[2], a))
            continue
        if ayar.get("alt"):                     # yazi altta, ust kisimdaki yuzler acik kalsin
            a = int(190 * max(0, (i - Y * 0.60) / (Y * 0.40)))
        elif ayar.get("yazi_y") is not None:      # yazi ustte, alttaki gorsel (armalar) acik kalsin
            a = int(150 * max(0, 1 - i / (Y * 0.34)))
        else:
            a = int(150 * max(0, (i - Y * 0.45) / (Y * 0.55)) + 90 * max(0, 1 - i / (Y * 0.3)))
        gd.line([(0, i), (G, i)], fill=(5, 8, 20, min(255, a)))
    k.alpha_composite(gr)
    d = ImageDraw.Draw(k)
    # satirlar: her biri sigdirilir, aralarinda sabit bosluk (ust uste binme yok)
    olcu = [_satir_sigdir(d, s, 940) for s in satirlar]
    bosluk = 44
    yuk = sum(bb[3] - bb[1] for _, bb in olcu) + bosluk * (len(olcu) - 1)
    if merkez is not None:
        y0 = int(merkez) - yuk // 2
    elif orta:
        y0 = 1290 - yuk // 2             # ekranin ortasinin biraz altinda; alt 300 px YouTube arayuzune birakilir
    else:
        y0 = int(ayar["yazi_y"]) if ayar.get("yazi_y") is not None else 1010 - yuk // 2 + 40
    renkler = [tuple(c) for c in ayar.get("renkler")] if ayar.get("renkler") else [E.YAZI, E.ALTIN, E.YAZI, E.ALTIN]
    for i, (s, (f, bb)) in enumerate(zip(satirlar, olcu)):
        h = bb[3] - bb[1]
        d.text((G // 2, y0 - bb[1] + h // 2 - h // 2), s, font=f, fill=renkler[i % 4], anchor="ma",
               stroke_width=9, stroke_fill=(3, 7, 18))
        y0 += h + bosluk
    logo = ayar.get("logo")
    if logo:
        lp = commons_dosya(logo, 600, os.path.join(gecici, "kapak_logo.png"))
        if lp:
            try:
                lg = Image.open(lp).convert("RGBA")
                a = lg.getchannel("A")
                beyaz = Image.new("RGBA", lg.size, (255, 255, 255, 255))
                beyaz.putalpha(a if a.getextrema()[0] < 250 else lg.convert("L").point(lambda v: 255 - v))
                beyaz = beyaz.resize((250, int(250 * beyaz.height / beyaz.width)))
                ust = max(380, 1010 - yuk // 2 + 40 - beyaz.height - 70)
                k.alpha_composite(beyaz, ((G - beyaz.width) // 2, ust))
            except Exception as e:
                mesaj(f"   kapak logo hatasi: {e}")
    logolar = ayar.get("logolar")
    if logolar:                                    # beyaz yuvarlak etiketler icinde marka logolari, fotograf ile yazi arasinda
        try:
            etk, toplam_g = [], 0
            for yol_l in logolar:
                lg = Image.open(os.path.join(KLASOR, yol_l)).convert("RGB")
                hh = 104; ww = int(lg.width * hh / lg.height)
                if ww > 330: ww = 330; hh = int(lg.height * ww / lg.width)
                lg = lg.resize((ww, hh), Image.LANCZOS)
                kutu = Image.new("RGBA", (ww + 44, hh + 36), (0, 0, 0, 0))
                ImageDraw.Draw(kutu).rounded_rectangle((0, 0, kutu.width - 1, kutu.height - 1), radius=26, fill=(255, 255, 255, 255))
                kutu.alpha_composite(lg.convert("RGBA"), (22, 18))
                etk.append(kutu); toplam_g += kutu.width
            bos = 30; x0 = (G - toplam_g - bos * (len(etk) - 1)) // 2
            for kutu in etk:
                k.alpha_composite(kutu, (x0, int(ayar.get("logolar_y", 880))))
                x0 += kutu.width + bos
        except Exception as e:
            mesaj(f"   kapak logolar hatasi: {e}")
    try:                                           # seri kimligi rozeti (sol ust)
        from kapak import font as _kf
        f = _kf(46)
        yz = ("MGO " + metin["seri"]) if metin.get("seri") else "MGO PARA HİKÂYELERİ"
        bb = ImageDraw.Draw(Image.new("RGBA", (10, 10))).textbbox((0, 0), yz, font=f)
        w, h = bb[2] - bb[0] + 56, bb[3] - bb[1] + 38
        r = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        rd = ImageDraw.Draw(r)
        rd.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=(15, 20, 35, 200), outline=(227, 179, 65, 255), width=4)
        rd.text((28 - bb[0], 19 - bb[1]), yz, font=f, fill=(244, 241, 232, 255))
        k.alpha_composite(r, (40, 110))
    except Exception as e:
        mesaj(f"   kapak rozet hatasi: {e}")
    return k


def kapak_yap(metin, yol, R=None):
    if R is None:
        import robot as R
    gecici = os.path.join(KLASOR, "gecici")
    os.makedirs(gecici, exist_ok=True)
    kapak_ciz(R, metin, gecici).convert("RGB").save(yol, quality=92)


# ---------------------------------------------------------------- zamanlama

def normalize(k):
    k = k.lower().replace("’", "'")
    return re.sub(r"[^\wçğıöşü']", "", k)


def an_bul(kelimeler, ifade, sonra=0.0):
    hedef = [normalize(x) for x in ifade.split()]
    n = len(hedef)
    norm = [normalize(w["yazi"]) for w in kelimeler]
    for i in range(len(norm) - n + 1):
        if norm[i:i + n] == hedef and kelimeler[i]["bas"] >= sonra - 1e-6:
            return kelimeler[i]["bas"]
    return None


# ---------------------------------------------------------------- fx cizimi

_KATMAN = {}


def _fx_ciz(fx, e, t, sahne_son, fk):
    """Bir efekti o ana kadar gecen sureyle (yerel = t - e['bas']) cizer."""
    y = t - e["bas"]
    tip = e["tip"]
    sure = e.get("sure") or max(0.5, sahne_son - e["bas"])
    if tip == "yazi":
        d = ImageDraw.Draw(fx)
        g = E.geri(y / 0.4)
        satirlar = e["satirlar"]
        renkler = [E.YAZI, E.ALTIN, E.YAZI, E.KIRMIZI]
        yy = e.get("y", {1: 700, 2: 640, 3: 540}.get(len(satirlar), 450))
        for i, s in enumerate(satirlar):
            b = e.get("boyut", 170 if i < 2 else 120)
            for _ in range(20):
                if d.textlength(s, font=E.anton(b)) <= 960 or b <= 60:
                    break
                b -= 6
            E.yazi(d, (fk["G"] // 2, yy - int(40 * (1 - g))), s, E.anton(b), tuple(e.get("renkler", renkler)[i % 4]), "mm", 8)
            yy += int(b * 1.15)
    elif tip == "sayac":
        E.ciz_sayac(fx, y, 0, e["hedef"], on=e.get("on", ""), son=e.get("son", ""), ondalik=e.get("ondalik", 0),
                    baslik=e.get("baslik", ""), etiket=e.get("etiket", ""), sure_sayma=e.get("sayma", 1.5),
                    merkez_y=e.get("y", 820))
    elif tip == "kaynak":
        E.ciz_kaynak(fx, y, e.get("yayin", ""), e.get("tarih", ""), e["satir"], e["deger"], e.get("rozet", "KESİN"),
                     merkez=(fk["G"] // 2, e.get("y", 820)), sure=sure)
    elif tip == "balon":
        E.ciz_balon(fx, y, e["satirlar"], baslik=e.get("baslik", "ŞÖYLE DÜŞÜN"), sure=sure,
                    merkez=(fk["G"] // 2, e.get("y", 800)))
    elif tip == "takvim":
        E.ciz_takvim(fx, y, e["yillar"], ay=e.get("ay", ""), merkez_y=e.get("y", 1000), simge=bool(e.get("simge", False)))
    elif tip == "kisi":
        E.ciz_kisi_karti(fx, y, e["ad"], e.get("rol", ""), e.get("buyuk", ""), sure=sure, merkez=(fk["G"] // 2, e.get("y", 860)))
    elif tip == "vurgu":                              # sari fosforlu kalem: kutuyu soldan saga boyar (konusmadaki an'a baglanir)
        b = e["kutu"]
        g = E.yumusak(y / e.get("anim", 0.55))
        x1 = b[0] + (b[2] - b[0]) * g
        if x1 > b[0] + 2:
            dd = ImageDraw.Draw(fx)
            dd.rounded_rectangle((b[0], b[1], x1, b[3]), radius=12, fill=(255, 224, 0, 120))
            dd.line((b[0], b[3] - 3, x1, b[3] - 3), fill=(255, 224, 0, 255), width=8)
    elif tip == "katman":                             # hazir seffaf PNG katmani (grafik cizgisi vb.) soldan saga acilir
        yol = os.path.join(KLASOR, e["dosya"])
        if yol not in _KATMAN:
            _KATMAN[yol] = Image.open(yol).convert("RGBA")
        im = _KATMAN[yol]
        g = E.yumusak(y / e.get("anim", 0.8))
        w = int(im.width * g)
        if w > 0:
            fx.alpha_composite(im.crop((0, 0, w, im.height)), (0, 0))
    elif tip == "kanim":                              # Kuba Short'u: kodla cizilen harita/grafik animasyonlari (kuba_anim.py)
        import kuba_anim
        kuba_anim.ciz(fx, e, y, sure)
    elif tip == "cember":
        m = e.get("merkez", [fk["G"] // 2, 795])
        E.ciz_cember(fx, y, tuple(m), tuple(e.get("yaricap", [400, 150])))
    elif tip == "ok":
        E.ciz_ok_rakam(fx, y, bool(e.get("yukari", False)), e.get("metin", ""), tuple(e.get("merkez", [935, 545])))
    elif tip == "konfeti":
        E.ciz_konfeti(fx, y, e.get("sure", 2.2))
    elif tip == "yorum":
        _yorum_ciz(fx, y, e, fk)


def _yorum_ciz(fx, y, e, fk):
    g = E.geri(y / 0.45)
    G = fk["G"]
    kat = Image.new("RGBA", (G, 700), (0, 0, 0, 0))
    d = ImageDraw.Draw(kat)
    yy = 150
    for i, s in enumerate(e["satirlar"]):
        b = 110
        while d.textlength(s, font=E.anton(b)) > 920 and b > 50:
            b -= 6
        E.yazi(d, (G // 2, yy), s, E.anton(b), E.YAZI if i % 2 == 0 else E.ALTIN, "mm", 7)
        yy += int(b * 1.2)
    d.rounded_rectangle([G // 2 - 330, yy + 30, G // 2 + 330, yy + 140], radius=56, fill=E.ALTIN + (255,))
    E.yazi(d, (G // 2, yy + 85), "YORUMLARA YAZ  👇" if False else "YORUMLARA YAZ", E.anton(64), (10, 14, 28), "mm")
    E.yapistir(fx, kat, (G // 2, e.get("y", 760)), olcek=0.8 + 0.2 * g, alfa=E.sinir(g))


VARSAYILAN_SES = {"yazi": [("whoosh", 0.6)], "sayac": [("tik", 0.4)] * 0, "kaynak": [("pop", 0.8)], "balon": [("pop", 0.9)],
                  "kisi": [("pop", 0.9)], "cember": [("vurus", 0.7)], "ok": [], "konfeti": [("konfeti", 0.7), ("ding", 0.8)],
                  "yorum": [("pop", 0.7), ("tik", 0.7)], "takvim": [], "vurgu": [("tik", 0.6)], "katman": [("whoosh", 0.4)], "kanim": []}


# ---------------------------------------------------------------- ana video

def klip_basi_yap(R, kanal_kodu, metin, cikis):
    """Videonun basina konusmaci klibi: panoda cerceveli (istege bagli egik + igneli), alt yazili, klibin kendi sesi acik."""
    import math
    import kisa_pano
    from PIL import ImageFilter
    from kapak import font as _kf
    kb = metin["klip_basi"]
    G, Y, FPS = R.G, R.Y, R.FPS
    gecici = R.GECICI_KLASOR
    sure = float(kb["sure"])
    klip = os.path.join(KLASOR, kb["dosya"])
    tahta = kisa_pano.tahta_klip(sure + 0.5, os.path.join(gecici, "klip_tahta.mp4"), R.ffmpeg_yolu())
    kw, kh = int(kb.get("w", 960)), int(kb.get("h", 960))
    cy = int(kb.get("merkez_y", 345 + kh // 2))
    cx = G // 2
    tilt = float(kb.get("egim", 0.0))                    # derece
    kenar = 14
    altin, beyaz = (227, 179, 65), (255, 255, 255)
    kucuk = _kf(int(kb.get("kaynak_boyut", 30)))
    baslik_f = _kf(62)

    def _sar(d, metin_, f, en):
        satirlar, cur = [], ""
        for w in metin_.split():
            deneme = (cur + " " + w).strip()
            if d.textlength(deneme, font=f) <= en or not cur:
                cur = deneme
            else:
                satirlar.append(cur)
                cur = w
        if cur:
            satirlar.append(cur)
        return satirlar

    # golge katmani (kliptan once, egik dikdortgen)
    ang = math.radians(tilt)
    hw, hh = kw / 2 + kenar, kh / 2 + kenar
    def _kose(ox=0, oy=0):
        pts = []
        for sx, sy in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)):
            pts.append((cx + ox + sx * math.cos(ang) - sy * math.sin(ang), cy + oy + sx * math.sin(ang) + sy * math.cos(ang)))
        return pts
    golge = Image.new("RGBA", (G, Y), (0, 0, 0, 0))
    ImageDraw.Draw(golge).polygon(_kose(10, 16), fill=(0, 0, 0, 160))
    golge = golge.filter(ImageFilter.GaussianBlur(14))
    golge_yol = os.path.join(gecici, "klip_golge.png")
    golge.save(golge_yol)

    # ust katman: rozet, baslik, igne, kaynak
    sabit = Image.new("RGBA", (G, Y), (0, 0, 0, 0))
    d = ImageDraw.Draw(sabit)
    yz = ("MGO " + metin["seri"]) if metin.get("seri") else "MGO PARA HİKÂYELERİ"
    rf = _kf(36)
    bb = d.textbbox((0, 0), yz, font=rf)
    w, h = bb[2] - bb[0] + 44, bb[3] - bb[1] + 30
    d.rounded_rectangle((36, 150, 36 + w, 150 + h), radius=h // 2, fill=(15, 20, 35, 190), outline=altin + (255,), width=3)
    d.text((36 + 22 - bb[0], 150 + 15 - bb[1]), yz, font=rf, fill=(244, 241, 232, 255))
    if kb.get("baslik"):
        d.text((G // 2, int(kb.get("baslik_y", 262))), kb["baslik"], font=baslik_f, fill=altin + (255,), anchor="mm", stroke_width=6, stroke_fill=(10, 14, 26, 255))
    if kb.get("igne", False):
        px, py = _kose()[0][0] * 0.5 + _kose()[1][0] * 0.5, _kose()[0][1] * 0.5 + _kose()[1][1] * 0.5 + 6
        d.ellipse((px - 20, py - 14, px + 24, py + 30), fill=(0, 0, 0, 90))
        d.ellipse((px - 22, py - 24, px + 22, py + 20), fill=(205, 40, 45, 255), outline=(120, 15, 20, 255), width=3)
        d.ellipse((px - 12, py - 16, px - 2, py - 6), fill=(255, 190, 190, 230))
    if kb.get("kaynak"):
        ky = _kose()[2][1] if tilt >= 0 else _kose()[3][1]
        d.text((G // 2, int(max(_kose()[2][1], _kose()[3][1])) + int(kb.get("kaynak_aralik", 34))), kb["kaynak"], font=kucuk, fill=(235, 235, 235, 235), anchor="mm", stroke_width=2, stroke_fill=(10, 14, 26, 255))

    alt = kb["altyazi"]       # [{bas, bit, yazi, soru}]
    sd = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    onbellek = {}

    def alt_katman(i):
        if i in onbellek:
            return onbellek[i]
        a = alt[i]
        im = Image.new("RGBA", (G, Y), (0, 0, 0, 0))
        dd = ImageDraw.Draw(im)
        yaz = R.buyuk_harf(a["yazi"], True)
        boyut = 76
        while True:
            f = _kf(boyut)
            sat = _sar(sd, yaz, f, G - 150)
            if len(sat) <= 3 or boyut <= 52:
                break
            boyut -= 4
        lh = int(boyut * 1.12)
        y0 = int(kb.get("alt_y", 1480)) - (len(sat) - 1) * lh // 2
        renk = altin if a.get("soru") else beyaz
        for k, sx in enumerate(sat):
            dd.text((G // 2, y0 + k * lh), sx, font=f, fill=renk + (255,), anchor="mm", stroke_width=9, stroke_fill=(10, 14, 26, 255))
        onbellek[i] = im
        return im

    kutu = f"[1:v]pad={kw + 2 * kenar}:{kh + 2 * kenar}:{kenar}:{kenar}:color=0xF4F1E8,format=rgba"
    if abs(tilt) > 0.01:
        kutu += f",rotate=a={ang:.5f}:c=none:ow=rotw({ang:.5f}):oh=roth({ang:.5f})"
    kutu += "[kl]"
    fc = (f"[0:v]scale={G}:{Y},fps={FPS}[b0];[b0][3:v]overlay=0:0[b];{kutu};"
          f"[b][kl]overlay=x={cx}-overlay_w/2:y={cy}-overlay_h/2:eof_action=pass[x];"
          f"[x][2:v]overlay=format=auto:shortest=1,format=yuv420p[v];"
          "[1:a]aformat=sample_rates=44100:channel_layouts=stereo,apad[a]")
    komut = [R.ffmpeg_yolu(), "-y", "-loglevel", "error", "-i", tahta, "-i", klip,
             "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{G}x{Y}", "-r", str(FPS), "-i", "-",
             "-loop", "1", "-i", golge_yol,
             "-filter_complex", fc,
             "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "160k",
             "-t", f"{sure:.3f}", "-movflags", "+faststart", cikis]
    hata = os.path.join(gecici, "klip_ffmpeg_hata.txt")
    with open(hata, "wb") as hf:
        islem = subprocess.Popen(komut, stdin=subprocess.PIPE, stderr=hf)
        n_kare = int(sure * FPS)
        try:
            for k in range(n_kare):
                t = k / FPS
                img = sabit.copy()
                for i, a in enumerate(alt):
                    if a["bas"] <= t < a["bit"]:
                        img.alpha_composite(alt_katman(i))
                        break
                islem.stdin.write(img.tobytes())
        except BrokenPipeError:
            pass
        islem.stdin.close()
        donus = islem.wait()
    if donus != 0:
        R.mesaj("HATA: klip bolumu yapilamadi:")
        print(open(hata, encoding="utf-8", errors="ignore").read()[-1500:])
        sys.exit(1)
    return sure


def klip_basi_ekle(R, video_yolu, klip_yolu):
    """klip bolumu + ana video -> tek video (yeniden kodlama)."""
    tmp = video_yolu + ".ana.mp4"
    os.replace(video_yolu, tmp)
    komut = [R.ffmpeg_yolu(), "-y", "-loglevel", "error", "-i", klip_yolu, "-i", tmp, "-filter_complex",
             "[0:v]fps=30,format=yuv420p[v0];[1:v]fps=30,format=yuv420p[v1];"
             "[0:a]aformat=sample_rates=44100:channel_layouts=stereo[a0];[1:a]aformat=sample_rates=44100:channel_layouts=stereo[a1];"
             "[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]",
             "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "160k",
             "-movflags", "+faststart", video_yolu]
    r = subprocess.run(komut, capture_output=True)
    if r.returncode != 0:
        R.mesaj("HATA: klip + ana video birlestirilemedi: " + r.stderr.decode("utf-8", "ignore")[-800:])
        os.replace(tmp, video_yolu)
        sys.exit(1)
    os.remove(tmp)


def video_yap(R, kanal_kodu, metin, ses_yolu, hiza, video_yolu):
    G, Y, FPS = R.G, R.Y, R.FPS
    gecici = R.GECICI_KLASOR
    os.makedirs(gecici, exist_ok=True)
    LISANSLAR.clear()
    BANLI_KLIP.clear()
    MIN_PARLAK[0] = int(metin.get("en_az_parlaklik", 0))
    BANLI_KLIP.update(int(x) for x in metin.get("yasak_klip", []))
    sahneler = metin["sahneler"]
    toplam = R.ses_suresi(ses_yolu) + 0.9
    baslar, bitisler, parcalar = R.zamanlamayi_hesapla(sahneler, hiza, toplam)
    sureler = [b - a for a, b in zip(baslar, bitisler)]
    kelimeler = [w for p in parcalar for w in p["kelimeler"]]
    R.mesaj(f"   v2 bicimi: {toplam:.1f} sn, {len(sahneler)} sahne")

    # --- efektler: zamanlar konusmadaki ifadelere baglanir
    efektler, sfx = [], [(0.05, "vurus", 0.8), (0.30, "whoosh", 0.7), (0.75, "pop", 0.5), (1.65, "zil", 0.9)]
    sarsintilar = []
    for i, s in enumerate(sahneler):
        for fx in s.get("fx", []):
            bas = baslar[i]
            if fx.get("an"):
                a = an_bul(kelimeler, fx["an"], baslar[i])
                if a is None:
                    R.mesaj(f"   UYARI: ifade bulunamadi, efekt atlandi: {fx['an']}")
                    continue
                bas = a
            bas = max(0.0, bas + fx.get("ofs", 0.0))
            e = dict(fx, bas=bas, sahne=i, sahne_son=bitisler[i])
            for _k in [k for k in fx if k.endswith("_an") and k != "an"]:      # *_an: konusmadaki ifadeye bagli goreli sure (sn)
                _a = an_bul(kelimeler, fx[_k], baslar[i])
                if _a is not None:
                    e[_k[:-3]] = max(0.0, _a - bas)
            if fx["tip"] == "kanim":
                import kuba_anim
                for _r, _ad, _g in kuba_anim.sesler(e):
                    sfx.append((bas + _r, _ad, _g))
            if fx["tip"] == "sarsinti":
                sarsintilar.append(bas)
                sfx += [(bas - 0.05, "vurus", 1.0)]
                continue
            efektler.append(e)
            for ad, g in VARSAYILAN_SES.get(fx["tip"], []):
                sfx.append((bas + (0.5 if ad == "tik" else 0), ad, g))
            if fx["tip"] == "sayac":
                for k in range(int(fx.get("sayma", 1.5) / 0.075)):
                    sfx.append((bas + k * 0.075, "tik", 0.4))
                sfx.append((bas + fx.get("sayma", 1.5), "ding", 0.9))
            if fx["tip"] == "takvim":
                for k in range(len(fx["yillar"])):
                    sfx.append((bas + 0.2 + k * 0.55, "tiktak" if k % 2 == 0 else "taktuk", 0.9))
            if fx["tip"] == "ok":
                sfx.append((bas, "vurus", 0.7))
    for b in baslar[1:]:
        sfx.append((b - 0.12, "whoosh", 0.55))
    e_abone2 = toplam - 3.7
    sfx += [(e_abone2 + 0.3, "pop", 0.5), (e_abone2 + 1.65, "zil", 0.9)]
    dizi = E.sfx_izi([x for x in sfx if x[1] in E.SFX and 0 <= x[0] < toplam], toplam)
    sfx_yolu = os.path.join(gecici, "sfx.wav")
    with wave.open(sfx_yolu, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(E.SR)
        w.writeframes((dizi * 32767).astype("<i2").tobytes())

    # --- arka plan gorselleri: ozel > Commons > Pixabay > sade zemin
    R.mesaj("   arka plan gorselleri araniyor...")
    bu_videoda, kullanilan_ad = set(), set()
    parca_yollari, parca_sureleri = [], []
    seffaf_sahneler = set()
    for i, s in enumerate(sahneler):
        sure = sureler[i]
        if s.get("pano"):                               # pano sahnesi: koyu keceli panoda iğneli buyuk gorseller (kisa_pano.py)
            kp = None
            try:
                import kisa_pano
                _og = [{"dosya": os.path.join(KLASOR, o["dosya"]), "bas": float(o.get("bas", 0.3))} for o in s["pano"]]
                kp = kisa_pano.pano_klip(_og, sure + 0.5, os.path.join(gecici, f"foto_pano_{i}.mp4"), R.ffmpeg_yolu())
            except Exception as ex:
                R.mesaj(f"   UYARI: pano yapilamadi: {str(ex)[:120]}")
            parca_yollari.append(kp)
            parca_sureleri.append(sure)
            continue
        if CL and s.get("cizim"):                      # cizim sahnesi: arkada hareketli para klibi (zemin="duz" ise koyu zemin)
            kp = None
            for _o in (s.get("ozel") or []):               # cizimin arkasinda kullanicinin kendi gorseli (hareketli)
                kp = R.ozel_klip(_o, sure, i)
                if kp:
                    if "karart" not in s["cizim"]:
                        s["cizim"]["acik"] = True       # kendi gorselim: karartma yok, acik ve net gorunsun
                    break
            if kp:
                pass
            elif s["cizim"].get("zemin") == "pano":         # cizim, koyu keceli pano zemininin ustunde (kisa_pano.py)
                try:
                    import kisa_pano
                    kp = kisa_pano.tahta_klip(sure + 0.5, os.path.join(gecici, f"foto_tahta_{i}.mp4"), R.ffmpeg_yolu())
                    if kp:
                        s["cizim"]["acik"] = True
                except Exception as ex:
                    R.mesaj(f"   UYARI: pano zemini yapilamadi: {str(ex)[:120]}")
            elif s["cizim"].get("zemin", metin.get("zemin", "para")) != "duz" and s["cizim"].get("sablon") != "hucum":
                kp = serbest_video(R, s["cizim"].get("zemin_ara") or s.get("zemin_ara") or metin.get("zemin_ara") or ["money", "cash", "banknotes", "coins"], bu_videoda, genis=bool(s["cizim"].get("genis")))   # konuya gore secilir (genis: insan klibi serbest)
            if kp:
                seffaf_sahneler.add(i)
            parca_yollari.append(kp)
            parca_sureleri.append(sure)
            continue
        n = 2 if (sure > 7.0 or (s.get("hv") and sure > 4.5)) else 1
        adaylar = []
        for o in s.get("ozel", []):
            k = R.ozel_klip(o, sure / n, len(adaylar))
            if k:
                adaylar.append(k)
        for q in s.get("ck", []):
            if len(adaylar) >= n:
                break
            foto = commons_foto(q, os.path.join(gecici, f"cm_{i}_{len(adaylar)}.jpg"), kullanilan_ad)
            if foto:
                kp = os.path.join(gecici, f"cm_{i}_{len(adaylar)}.mp4")
                if R.foto_klibi_yap(foto, sure / n + 0.4, kp, len(adaylar) + i):
                    adaylar.append(kp)
        if len(adaylar) < n and s.get("hv"):
            kp = serbest_video(R, s["hv"], bu_videoda)
            if kp:
                adaylar.append(kp)
        if len(adaylar) < n and s.get("ara") and R.pixabay_anahtari():
            try:
                kp = R.arka_plan_bul_liste(s["ara"], sure / n, bu_videoda)
                if kp:
                    adaylar.append(kp)
            except Exception as ex:
                R.mesaj(f"   Pixabay hatasi: {str(ex)[:100]}")
        if not adaylar:
            parca_yollari.append(None)
            parca_sureleri.append(sure)
            continue
        for j in range(n):
            parca_yollari.append(adaylar[j % len(adaylar)])
            parca_sureleri.append(sure / n)
    arka = R.arka_plan_videosu_yap(parca_yollari, parca_sureleri, os.path.join(gecici, "arka_plan.mp4"), kanal_kodu)
    R.mesaj(f"   arka plan: {sum(1 for p in parca_yollari if p)}/{len(parca_yollari)} klip")

    muzik_yolu = os.path.join(gecici, "muzik_v2.wav")
    if metin.get("muzik") == "trap":
        muzik = muzik_uret.trap_uret(muzik_yolu, int(toplam) + 3)
    elif metin.get("muzik") == "hareketli":      # kodla uretilen, telifsiz, orta tempolu (116 bpm) ritimli muzik
        muzik = muzik_uret.muzik_uret(muzik_yolu, int(toplam) + 3)
    else:
        # Once hazir (gercek, telifsiz) muzik kutuphanesi: muzik/<hava>/ klasoru; bos ise kodla uretilen muzige dus
        muzik = R.muzik_sec(metin.get("muzik") or R.VARSAYILAN_MUZIK.get(kanal_kodu, "merak"))
        R.mesaj(f"   muzik: {os.path.basename(muzik) if muzik else 'uretilen (kutuphane bos)'}")
        if not muzik:
            muzik = muzik_uret.muzik_uret(muzik_yolu, int(toplam) + 3)
    kapak = kapak_ciz(R, metin, gecici)
    kanal = R.KANALLAR[kanal_kodu]
    c = R.Cizici(kanal, kanal_kodu)
    fk = {"G": G, "Y": Y}

    cizimler = []
    if CL:
        for i, s in enumerate(sahneler):
            if s.get("cizim"):
                eksik = CL.dogrula(s["cizim"])
                if eksik:
                    R.mesaj(f"   UYARI: cizimde bilinmeyen nesne: {eksik}")
                cizimler.append((baslar[i], bitisler[i], s["cizim"], i in seffaf_sahneler))
        if cizimler:
            R.mesaj(f"   cizim sahneleri: {len(cizimler)}")

    # seri kimligi rozeti (Mustafa karari 2026-11-16): sol ustte sabit "MGO Para Hikayeleri"
    def _rozet_yap():
        from kapak import font as _kf
        f = _kf(36)
        yz = ("MGO " + metin["seri"]) if metin.get("seri") else "MGO PARA HİKÂYELERİ"
        bb = ImageDraw.Draw(Image.new("RGBA", (10, 10))).textbbox((0, 0), yz, font=f)
        w, h = bb[2] - bb[0] + 44, bb[3] - bb[1] + 30
        r = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(r)
        d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=(15, 20, 35, 175), outline=(227, 179, 65, 255), width=3)
        d.text((22 - bb[0], 15 - bb[1]), yz, font=f, fill=(244, 241, 232, 255))
        return r
    try:
        rozet = _rozet_yap()
    except Exception as ex:
        rozet = None
        R.mesaj(f"   UYARI: rozet yapilamadi: {str(ex)[:80]}")

    def kare(t):
        cz = None
        for b0, b1, spec, sef in cizimler:
            if b0 <= t < b1:
                try:
                    cz = CL.cizim_kare(spec, t - b0, b1 - b0, sef)
                except Exception as ex:
                    R.mesaj(f"   UYARI: cizim sahnesi cizilemedi: {str(ex)[:100]}")
                if cz is not None and t - b0 < 0.12:           # sahne basinda kisa yumusak gecis
                    a = (t - b0) / 0.12
                    cz.putalpha(cz.getchannel("A").point(lambda v: int(v * a)))
                break
        if cz is not None:
            img = cz
            img.alpha_composite(c.golge)
            if rozet is None:
                img.alpha_composite(c.ust, (0, 0))
        else:
            img = c.golge.copy()
            if rozet is None:   # eski "MGO FINANS" ust yazisi rozetle ust uste biniyordu (Mustafa, 19 Kasim): rozet varsa kullanilmaz
                img.alpha_composite(c.ust, (0, 0))
        fx = Image.new("RGBA", (G, Y), (0, 0, 0, 0))
        for e in efektler:
            if e["bas"] <= t < (e["bas"] + e["sure"] if e.get("sure") else e["sahne_son"]):
                _fx_ciz(fx, e, t, e["sahne_son"], fk)
        if 0.3 <= t <= 3.7 and not metin.get("klip_basi") and not metin.get("kapaksiz"):
            E.ciz_abone(fx, t - 0.3, sure=3.4)
        if e_abone2 <= t <= e_abone2 + 3.4:
            E.ciz_abone(fx, t - e_abone2, sure=3.4)
        # "SONUNU KACIRMA! SURPRIZ VAR" yazisi kaldirildi (Mustafa karari 2026-11-07); abone animasyonlari kalir
        for b in sarsintilar:
            if b <= t < b + 0.9:
                p = (t - b) / 0.9
                sal = int(26 * (1 - p))
                dx, dy = int(np.sin(t * 90) * sal), int(np.cos(t * 77) * sal)
                zoom = 1 + 0.07 * np.sin(np.pi * min(1, p * 1.6))
                w2, h2 = int(G * zoom), int(Y * zoom)
                z = fx.resize((w2, h2), Image.BILINEAR)
                fx = Image.new("RGBA", (G, Y), (0, 0, 0, 0))
                fx.alpha_composite(z.crop(((w2 - G) // 2 + dx, (h2 - Y) // 2 + dy, (w2 - G) // 2 + dx + G, (h2 - Y) // 2 + dy + Y)), (0, 0))
        img.alpha_composite(fx)
        if rozet is not None:
            img.alpha_composite(rozet, (36, 150))
        parca = None
        for p in parcalar:
            if p["bas"] <= t:
                parca = p
        if parca:
            c._altyazi_ciz(ImageDraw.Draw(img), parca, t)
        if t < 0.9 and not metin.get("klip_basi") and not metin.get("kapaksiz"):
            a = 1.0 if t < 0.55 else max(0.0, 1 - (t - 0.55) / 0.35)
            kp = kapak.copy()
            kp.putalpha(kp.getchannel("A").point(lambda v: int(v * a)))
            img.alpha_composite(kp)
        return img

    ses_f = ("[2:a]loudnorm=I=-16:TP=-2:LRA=7,aresample=44100,aformat=sample_rates=44100:channel_layouts=stereo,apad,asplit=2[ses][yan];"
             f"[3:a]aformat=sample_rates=44100:channel_layouts=stereo,volume={R.MUZIK_SESI * float(metin.get('muzik_carpan', 1.0))},afade=t=in:d=0.8,"
             f"afade=t=out:st={max(0, toplam - 1.6):.2f}:d=1.6[m0];"
             "[m0][yan]sidechaincompress=threshold=0.02:ratio=6:attack=10:release=450[muzik];"
             "[4:a]aformat=sample_rates=44100:channel_layouts=stereo,volume=0.9[sfx];"
             "[ses][muzik][sfx]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9,"
             "aresample=44100,alimiter=limit=0.95[a]")
    arka_girdi = ["-i", arka] if arka else ["-f", "lavfi", "-i", f"color=c={R.PALET[kanal_kodu]['hex']}:s={G}x{Y}:r={FPS}:d={toplam:.3f}"]
    komut = [R.ffmpeg_yolu(), "-y", "-loglevel", "error"] + arka_girdi + [
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{G}x{Y}", "-r", str(FPS), "-i", "-",
        "-i", ses_yolu, "-stream_loop", "-1", "-i", muzik, "-i", sfx_yolu,
        "-filter_complex", "[0:v][1:v]overlay=format=auto:shortest=1,format=yuv420p[v];" + ses_f,
        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-c:a", "aac", "-b:a", "160k", "-t", f"{toplam:.3f}", "-movflags", "+faststart", video_yolu]
    hata = os.path.join(gecici, "ffmpeg_hata.txt")
    with open(hata, "wb") as hf:
        islem = subprocess.Popen(komut, stdin=subprocess.PIPE, stderr=hf)
        n_kare = int(toplam * FPS)
        try:
            for k in range(n_kare):
                islem.stdin.write(kare(k / FPS).tobytes())
                if k % (FPS * 5) == 0:
                    R.mesaj(f"   video %{int(100 * k / n_kare)}")
        except BrokenPipeError:
            pass
        islem.stdin.close()
        donus = islem.wait()
    video_yap.grafik_araliklari = [(a, b) for a, b, _c, sef in cizimler]   # cizim sahneleri bilerek koyu zeminli
    video_yap.lisanslar = list(LISANSLAR)
    if donus != 0:
        R.mesaj("HATA: v2 video birlestirilemedi:")
        print(open(hata, encoding="utf-8", errors="ignore").read()[-1500:])
        sys.exit(1)
    if metin.get("klip_basi"):                       # konusmaci klibi + bizim devam konusmamiz
        R.mesaj("   klip bolumu hazirlaniyor...")
        kp = os.path.join(gecici, "klip_bolumu.mp4")
        ks = klip_basi_yap(R, kanal_kodu, metin, kp)
        klip_basi_ekle(R, video_yolu, kp)
        video_yap.grafik_araliklari = [(a + ks, b + ks) for a, b in video_yap.grafik_araliklari] + [(0.0, ks)]
        R.mesaj(f"   klip + devam birlestirildi (klip {ks:.1f} sn)")


def aciklamaya_ekle(video_yolu, lisanslar):
    """Foto lisans notlari videoda DEGIL, YouTube aciklamasinda gorunur."""
    if not lisanslar:
        return
    import json
    yol = os.path.splitext(video_yolu)[0] + ".json"
    try:
        with open(yol, encoding="utf-8") as f:
            b = json.load(f)
        b["aciklama"] = b["aciklama"].rstrip() + "\n\nGörseller: " + " | ".join(lisanslar)
        with open(yol, "w", encoding="utf-8") as f:
            json.dump(b, f, ensure_ascii=False, indent=2)
    except Exception as e:
        mesaj(f"   lisans notu eklenemedi: {e}")
