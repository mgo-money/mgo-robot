# MGO YouTube Robotu v3 - Shorts video yapici
# Kullanim:  python robot.py money    (MGO Money icin)
#            python robot.py finans   (MGO Finans icin)
#
# Format: arka plan videolari + hareketli yazilar + sayaclar + gercek fiyat grafikleri + altyazi

import base64
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import time

import requests
from PIL import Image, ImageDraw, ImageFont

KLASOR = os.path.dirname(os.path.abspath(__file__))
VIDEO_KLASORU = os.path.join(KLASOR, "videolar")
GECICI_KLASOR = os.path.join(KLASOR, "gecici")

KANALLAR = {
    "money": {
        "ad": "MGO MONEY",
        "renk": (47, 191, 113),
        "uyari": "For educational purposes only. Not financial advice.",
        "ses_id": "nPczCjzI2devNBz1zQrb",  # Brian
        "model": "eleven_multilingual_v2",
        "ayarlar": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.3, "speed": 1.1},
        "turkce": False,
    },
    "finans": {
        "ad": "MGO FİNANS",
        "renk": (227, 179, 65),
        "uyari": "Sadece eğitim amaçlıdır.",
        "ses_id": "G6k0b3h89FXUrNHpj4Jz",  # Mustafa 10 (enerjik kayit, 2026-11-08). Eski: Mustafa 6 EgF7injBZVzS0D9gdMLg, Fatih 7VqWGAWwo2HMrylfKrcm
        "model": "eleven_v4",              # v4: klonu daha dogru yakalar (Mustafa secimi 2026-11-07); eski: eleven_v3
        "ses_filtresi": True,             # SES_FILTRESI (Mustafa 10 icin temizleme)
        "turkce": True,
    },
}

# Grafik icin Binance sembolleri (ucretsiz, anahtar gerekmez)
GRAFIKLER = {
    "BTC": {"sembol": "BTCUSDT", "money": "Bitcoin (USD)", "finans": "Bitcoin (USD)", "on": "$"},
    "ALTIN": {"sembol": "PAXGUSDT", "money": "Gold (USD / oz)", "finans": "Altın (USD / ons)", "on": "$"},
    "DOLAR": {"sembol": "USDTTRY", "money": "USD / TRY", "finans": "Dolar / TL", "on": "₺"},
    "EURO": {"sembol": "EURUSDT", "money": "EUR / USD", "finans": "Euro / Dolar", "on": "$"},
}

SES_MODELI = "eleven_multilingual_v2"
# Grafik sahnelerinin arkasindaki goruntu (sahnede "gorsel" yoksa): konuya uyan, test edilmis aramalar
GRAFIK_ARKA = {"ALTIN": ["gold bars", "trader screens"], "DOLAR": ["dollar bills", "stock chart"],
               "EURO": ["euro money", "stock chart"], "BTC": ["trader screens", "stock chart"]}
G, Y = 1080, 1920
FPS = 30
ZEMIN = (11, 22, 18)
IZGARA = (19, 33, 27)
PANEL = (17, 31, 25)
YAZI = (244, 241, 232)
SOLUK = (150, 160, 150)
KIRMIZI = (226, 72, 61)

# Kanal kimligi: her kanalin kendi zemin / panel / golge rengi ve goruntu renk tonu
PALET = {
    # MGO Finans: koyu lacivert + altin sarisi
    "finans": {"zemin": (9, 17, 38), "panel": (14, 27, 58), "cerceve": (70, 88, 130, 255),
               "golge": (3, 8, 22), "kontur": (3, 7, 18), "hex": "0x091126",
               "ton": "colorbalance=rs=-0.03:bs=0.07:rm=-0.02:bm=0.04:rh=0.05:bh=-0.04"},
    # MGO Money: siyah + yesil
    "money": {"zemin": (8, 10, 9), "panel": (17, 21, 19), "cerceve": (55, 85, 66, 255),
              "golge": (2, 5, 3), "kontur": (2, 4, 3), "hex": "0x080A09",
              "ton": "colorbalance=rs=-0.03:gs=0.05:bs=-0.02:gm=0.02"},
}


def mesaj(yazi):
    print(">> " + yazi, flush=True)


# ---------------------------------------------------------------- yardimcilar

_font_onbellek = {}


def font(boyut, kalin=True):
    anahtar = (boyut, kalin)
    if anahtar in _font_onbellek:
        return _font_onbellek[anahtar]
    if kalin:
        adaylar = [r"C:\Windows\Fonts\seguibl.ttf", r"C:\Windows\Fonts\segoeuib.ttf",
                   r"C:\Windows\Fonts\arialbd.ttf",
                   "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
    else:
        adaylar = [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf",
                   "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    f = None
    for yol in adaylar:
        if os.path.exists(yol):
            f = ImageFont.truetype(yol, boyut)
            break
    if f is None:
        f = ImageFont.load_default(boyut)
    _font_onbellek[anahtar] = f
    return f


def buyuk_harf(yazi, turkce):
    if turkce:
        yazi = yazi.replace("i", "İ").replace("ı", "I")
    return yazi.upper()


def satirlara_bol(cizim, yazi, f, en_fazla):
    satirlar, satir = [], ""
    for kelime in yazi.split():
        deneme = (satir + " " + kelime).strip()
        if cizim.textlength(deneme, font=f) <= en_fazla:
            satir = deneme
        else:
            if satir:
                satirlar.append(satir)
            satir = kelime
    if satir:
        satirlar.append(satir)
    return satirlar


def karistir(a, b, oran):
    return tuple(int(x * oran + y * (1 - oran)) for x, y in zip(a, b))


def yumusak(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def saydamlik(katman, oran):
    if oran >= 1:
        return katman
    k = katman.copy()
    k.putalpha(k.getchannel("A").point(lambda a: int(a * oran)))
    return k


def ffmpeg_yolu():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


# ---------------------------------------------------------------- dosyalar

def anahtar_oku():
    yol = os.path.join(KLASOR, "anahtar.txt")
    if not os.path.exists(yol):
        mesaj("HATA: anahtar.txt bulunamadi.")
        sys.exit(1)
    with open(yol, encoding="utf-8-sig") as f:
        return f.read().strip()


def metinleri_oku():
    with open(os.path.join(KLASOR, "metinler.json"), encoding="utf-8") as f:
        return json.load(f)


def metinleri_kaydet(metinler):
    with open(os.path.join(KLASOR, "metinler.json"), "w", encoding="utf-8") as f:
        json.dump(metinler, f, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------- ses

# Mustafa'nin onayladigi "6_puruzsuz_ve_kalin" filtresi: gurultu temizle, tizi yumusat, ses hafif kalin ve dolgun.
# asetrate*atempo = 1 oldugundan sure ve harf zamanlari degismez.
SES_FILTRESI = ("highpass=f=90,adeclick=w=55:o=75:a=2:t=2:b=2,afftdn=nr=16:nf=-38:tn=1,"
                "equalizer=f=160:t=q:w=1:g=-2,equalizer=f=2800:t=q:w=1:g=1.5,highshelf=f=7500:g=-3,"
                "deesser=i=0.6:m=0.5:f=0.5,"
                "acompressor=threshold=-20dB:ratio=1.8:attack=25:release=250,"
                "loudnorm=I=-14:TP=-1.5:LRA=9")   # Mustafa 10 icin (Mustafa onayi 2026-11-08): hisirti/dudak sesi azaltilmis, sert kesme yok


def ses_isle(ses_yolu, kanal):
    """Kanalda ses_filtresi aciksa uretilen sesi filtreden gecirir (yerinde). Hata olursa ham ses kalir."""
    if not kanal.get("ses_filtresi"):
        return
    gecici = ses_yolu + ".f.mp3"
    sure0 = ses_suresi(ses_yolu)
    r = subprocess.run([ffmpeg_yolu(), "-y", "-loglevel", "error", "-i", ses_yolu, "-af", SES_FILTRESI,
                        "-c:a", "libmp3lame", "-b:a", "192k", gecici], capture_output=True, text=True)
    if r.returncode == 0 and os.path.exists(gecici) and abs(ses_suresi(gecici) - sure0) < 0.4:
        os.replace(gecici, ses_yolu)
        mesaj("   ses filtresi uygulandi (temizleme)")
    else:
        mesaj("Not: ses filtresi uygulanamadi, ham ses kullaniliyor: " + (r.stderr or "")[-150:])
        if os.path.exists(gecici):
            os.remove(gecici)


TELAFFUZ_DOSYA = os.path.join(KLASOR, "telaffuz.json")


def telaffuz_uygula(metin):
    """Sozlukteki kelimeleri SADECE ses icin degistirir. Doner: (yeni_metin, [(orj_bas, orj_bit, yeni_bas, yeni_bit)])."""
    import re
    try:
        with open(TELAFFUZ_DOSYA, encoding="utf-8") as f:
            soz = {k: v for k, v in json.load(f).items() if not k.startswith("_")}
    except Exception:
        return metin, []
    if not soz:
        return metin, []
    kalip = re.compile(r"(?<![\wçğıöşüÇĞİÖŞÜ])(" + "|".join(re.escape(k) for k in sorted(soz, key=len, reverse=True))
                       + r")(?![\wçğıöşüÇĞİÖŞÜ])", re.IGNORECASE)
    kucuk = {k.lower(): v for k, v in soz.items()}
    parcalar, harita, son, yeni_uz = [], [], 0, 0
    for m in kalip.finditer(metin):
        parcalar.append(metin[son:m.start()])
        yeni_uz += m.start() - son
        yeni = kucuk[m.group(1).lower()]
        harita.append((m.start(), m.end(), yeni_uz, yeni_uz + len(yeni)))
        parcalar.append(yeni)
        yeni_uz += len(yeni)
        son = m.end()
    parcalar.append(metin[son:])
    return "".join(parcalar), harita


def telaffuz_geri(hiza, metin, yeni_metin, harita):
    """Zamanlari yeni_metin'den ORIJINAL metne cevirir (altyazi orijinal yaziyla kalir)."""
    if not harita:
        return hiza
    try:
        n = len(yeni_metin)
        if len(hiza["baslar"]) != n:
            return hiza
        baslar, bitisler, yp, op = [], [], 0, 0
        for ob, oe, nb, ne in harita:
            for i in range(ob - op):               # degismeyen kisim
                baslar.append(hiza["baslar"][yp + i]); bitisler.append(hiza["bitisler"][yp + i])
            b0, b1 = hiza["baslar"][nb], hiza["bitisler"][ne - 1]
            k = oe - ob
            for i in range(k):                      # degisen kelime: sure esit bolunur
                baslar.append(b0 + (b1 - b0) * i / k); bitisler.append(b0 + (b1 - b0) * (i + 1) / k)
            yp, op = ne, oe
        for i in range(len(metin) - op):
            baslar.append(hiza["baslar"][yp + i]); bitisler.append(hiza["bitisler"][yp + i])
        if len(baslar) != len(metin):
            return hiza
        return {"harfler": list(metin), "baslar": baslar, "bitisler": bitisler}
    except Exception:
        return hiza


def sesi_olustur(metin, kanal, ses_yolu):
    """Telaffuz sozlugu uygulanir (sadece sese), zamanlar orijinal metne geri cevrilir."""
    if kanal.get("turkce"):
        yeni, harita = telaffuz_uygula(metin)
        if harita:
            mesaj(f"   telaffuz sozlugu: {len(harita)} kelime sese ozel yazildi")
            hiza = _sesi_olustur_ham(yeni, kanal, ses_yolu)
            return telaffuz_geri(hiza, metin, yeni, harita)
    return _sesi_olustur_ham(metin, kanal, ses_yolu)


def _sesi_olustur_ham(metin, kanal, ses_yolu):
    """ElevenLabs: ses + her harfin zamani (altyazi icin)."""
    ses_id = kanal["ses_id"]
    govde = {"text": metin, "model_id": kanal.get("model", SES_MODELI)}
    if kanal.get("ayarlar"):
        govde["voice_settings"] = kanal["ayarlar"]
    basliklar = {"xi-api-key": anahtar_oku(), "Content-Type": "application/json"}

    # Kalici ses onbellegi: ayni ses+model+metin tekrar istenirse kredi harcanmaz (Actions cache ile calismalar arasi kalir)
    import hashlib
    onbellek = os.path.join(KLASOR, "ses_onbellek")
    os.makedirs(onbellek, exist_ok=True)
    h = hashlib.sha1((ses_id + govde["model_id"] + json.dumps(govde.get("voice_settings", {}), sort_keys=True) + metin)
                     .encode("utf-8")).hexdigest()[:20]
    o_mp3, o_js = os.path.join(onbellek, h + ".mp3"), os.path.join(onbellek, h + ".json")
    if os.path.exists(o_mp3) and os.path.exists(o_js):
        try:
            with open(o_js, encoding="utf-8") as f:
                kayit = json.load(f)
            shutil.copyfile(o_mp3, ses_yolu)
            mesaj("   ses onbellekten alindi (kredi harcanmadi)")
            return kayit
        except Exception:
            pass

    yanit = requests.post(
        f"https://api.elevenlabs.io/v1/text-to-speech/{ses_id}/with-timestamps",
        params={"output_format": "mp3_44100_128"}, headers=basliklar, json=govde, timeout=180,
    )
    if yanit.status_code == 200:
        veri = yanit.json()
        with open(ses_yolu, "wb") as f:
            f.write(base64.b64decode(veri["audio_base64"]))
        hiza = veri.get("alignment") or veri.get("normalized_alignment")
        if hiza and hiza.get("characters"):
            kayit = {
                "harfler": hiza["characters"],
                "baslar": hiza["character_start_times_seconds"],
                "bitisler": hiza["character_end_times_seconds"],
            }
            try:
                shutil.copyfile(ses_yolu, o_mp3)
                with open(o_js, "w", encoding="utf-8") as f:
                    json.dump(kayit, f)
            except Exception:
                pass
            return kayit
    else:
        mesaj(f"Not: zamanli ses alinamadi ({yanit.status_code}), normal ses deneniyor.")

    # Yedek: zaman bilgisi olmadan ses al, zamanlari tahmin et
    yanit = requests.post(
        f"https://api.elevenlabs.io/v1/text-to-speech/{ses_id}",
        params={"output_format": "mp3_44100_128"}, headers=basliklar, json=govde, timeout=180,
    )
    if yanit.status_code != 200:
        mesaj(f"HATA: ElevenLabs ses yapamadi ({yanit.status_code}): {yanit.text[:300]}")
        sys.exit(1)
    with open(ses_yolu, "wb") as f:
        f.write(yanit.content)
    sure = ses_suresi(ses_yolu)
    agirlik = [0.4 if h.isspace() else (3.0 if h in ".?!:" else (1.8 if h in ",;" else 1.0)) for h in metin]
    toplam = sum(agirlik)
    baslar, bitisler, t = [], [], 0.05
    for a in agirlik:
        d = (sure - 0.1) * a / toplam
        baslar.append(t)
        bitisler.append(t + d)
        t += d
    return {"harfler": list(metin), "baslar": baslar, "bitisler": bitisler}


SES_HIZI = 1.05          # konusma hafif hizlansin (akici, tempolu)
ES_EN_FAZLA = 0.22       # cumle arasi bosluk en fazla bu kadar (sn)


def sesi_sikilastir(ses_yolu, hiza):
    """Konusma 0. saniyede baslasin, aralardaki uzun esler kisalsin, hafif hizlansin.
    Altyazi zamanlari da ayni oranda kaydirilir. Hata olursa ses oldugu gibi kalir."""
    import re
    try:
        ff = ffmpeg_yolu()
        r = subprocess.run([ff, "-i", ses_yolu, "-af", "silencedetect=noise=-38dB:d=0.28", "-f", "null", "-"],
                           capture_output=True, text=True, errors="ignore")
        bas = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r.stderr)]
        bit = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
        toplam = ses_suresi(ses_yolu)
        if len(bit) < len(bas):
            bit.append(toplam)
        kesilen = []   # (a, b): silinecek aralik
        for b0, b1 in zip(bas, bit):
            b0 = max(b0, 0.0)
            if b0 <= 0.01:
                a, b = 0.0, b1 - 0.03          # bastaki bosluk
            elif b1 >= toplam - 0.05:
                continue                        # sondaki bosluga dokunma
            else:
                a, b = b0 + ES_EN_FAZLA, b1 - 0.04
            if b - a > 0.05:
                kesilen.append((a, b))
        if not kesilen:
            return hiza
        ifade = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in kesilen)
        gecici = ses_yolu + ".yeni.mp3"
        af = f"aselect='not({ifade})',asetpts=N/SR/TB,atempo={SES_HIZI}"
        r = subprocess.run([ff, "-y", "-i", ses_yolu, "-af", af, "-b:a", "128k", gecici],
                           capture_output=True, text=True, errors="ignore")
        if r.returncode != 0 or not os.path.exists(gecici) or ses_suresi(gecici) < 3:
            return hiza

        def esle(t):
            return (t - sum(max(0.0, min(t, b) - a) for a, b in kesilen)) / SES_HIZI
        yeni = {"harfler": hiza["harfler"],
                "baslar": [esle(t) for t in hiza["baslar"]],
                "bitisler": [esle(t) for t in hiza["bitisler"]]}
        os.replace(gecici, ses_yolu)
        mesaj(f"Ses sikilastirildi: {toplam:.1f} sn -> {ses_suresi(ses_yolu):.1f} sn")
        return yeni
    except Exception as e:
        mesaj(f"Not: ses sikilastirilamadi ({e}), oldugu gibi kullaniliyor.")
        return hiza


def ses_suresi(ses_yolu):
    import re
    sonuc = subprocess.run([ffmpeg_yolu(), "-i", ses_yolu], capture_output=True, text=True, errors="ignore")
    b = re.search(r"Duration: (\d+):(\d+):([\d.]+)", sonuc.stderr)
    s, d, sn = b.groups()
    return int(s) * 3600 + int(d) * 60 + float(sn)


# ---------------------------------------------------------------- fiyat verisi

COINGECKO = {"BTC": "bitcoin", "ALTIN": "pax-gold"}
FRANKFURTER = {"DOLAR": ("USD", "TRY"), "EURO": ("EUR", "USD")}


def _gunluk_kayit(yazi):
    try:
        with open(os.path.join(GECICI_KLASOR, "grafik_kayit.txt"), "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + yazi + "\n")
    except Exception:
        pass


def fiyatlari_getir(kod, gun=90):
    import datetime
    bilgi = GRAFIKLER[kod]
    basliklar = {"User-Agent": "Mozilla/5.0 (MGO robot)"}

    # 1) Binance
    for adres in ["https://api.binance.com", "https://data-api.binance.vision"]:
        try:
            yanit = requests.get(adres + "/api/v3/klines",
                                 params={"symbol": bilgi["sembol"], "interval": "1d", "limit": gun},
                                 headers=basliklar, timeout=20)
            if yanit.status_code == 200 and isinstance(yanit.json(), list) and len(yanit.json()) > 5:
                return [float(m[4]) for m in yanit.json()]
            _gunluk_kayit(f"{kod} {adres}: {yanit.status_code} {yanit.text[:200]}")
        except Exception as e:
            _gunluk_kayit(f"{kod} {adres}: {e}")

    # 1b) Yahoo Finance (altin vadeli, bitcoin, kurlar)
    yahoo = {"BTC": "BTC-USD", "ALTIN": "GC=F", "DOLAR": "TRY=X", "EURO": "EURUSD=X"}.get(kod)
    if yahoo:
        for sunucu in ["query1", "query2"]:
            try:
                yanit = requests.get(f"https://{sunucu}.finance.yahoo.com/v8/finance/chart/{yahoo}",
                                     params={"range": "3mo", "interval": "1d"}, headers=basliklar, timeout=20)
                if yanit.status_code == 200:
                    kapanis = yanit.json()["chart"]["result"][0]["indicators"]["quote"][0]["close"]
                    kapanis = [k for k in kapanis if k]
                    if len(kapanis) > 5:
                        return kapanis[-gun:]
                _gunluk_kayit(f"{kod} yahoo-{sunucu}: {yanit.status_code} {yanit.text[:200]}")
            except Exception as e:
                _gunluk_kayit(f"{kod} yahoo-{sunucu}: {e}")

    # 1c) Coinbase ve Kraken (kripto / tokenize altin)
    coinbase = {"BTC": "BTC-USD", "ALTIN": "PAXG-USD"}.get(kod)
    if coinbase:
        try:
            yanit = requests.get(f"https://api.exchange.coinbase.com/products/{coinbase}/candles",
                                 params={"granularity": 86400}, headers=basliklar, timeout=20)
            if yanit.status_code == 200 and len(yanit.json()) > 5:
                return [m[4] for m in reversed(yanit.json())][-gun:]
            _gunluk_kayit(f"{kod} coinbase: {yanit.status_code} {yanit.text[:200]}")
        except Exception as e:
            _gunluk_kayit(f"{kod} coinbase: {e}")
    kraken = {"BTC": "XBTUSD", "ALTIN": "PAXGUSD"}.get(kod)
    if kraken:
        try:
            yanit = requests.get("https://api.kraken.com/0/public/OHLC",
                                 params={"pair": kraken, "interval": 1440}, headers=basliklar, timeout=20)
            if yanit.status_code == 200 and not yanit.json().get("error"):
                sonuc = yanit.json()["result"]
                anahtar = [k for k in sonuc if k != "last"][0]
                return [float(m[4]) for m in sonuc[anahtar]][-gun:]
            _gunluk_kayit(f"{kod} kraken: {yanit.status_code} {yanit.text[:200]}")
        except Exception as e:
            _gunluk_kayit(f"{kod} kraken: {e}")

    # 2) Doviz: Avrupa Merkez Bankasi verisi (Frankfurter)
    if kod in FRANKFURTER:
        baz, hedef = FRANKFURTER[kod]
        bas = (datetime.date.today() - datetime.timedelta(days=gun)).isoformat()
        try:
            yanit = requests.get(f"https://api.frankfurter.app/{bas}..",
                                 params={"from": baz, "to": hedef}, headers=basliklar, timeout=20)
            if yanit.status_code == 200:
                oranlar = yanit.json()["rates"]
                return [oranlar[g][hedef] for g in sorted(oranlar)]
            _gunluk_kayit(f"{kod} frankfurter: {yanit.status_code} {yanit.text[:200]}")
        except Exception as e:
            _gunluk_kayit(f"{kod} frankfurter: {e}")

    # 3) Kripto / altin: CoinGecko
    if kod in COINGECKO:
        try:
            yanit = requests.get(f"https://api.coingecko.com/api/v3/coins/{COINGECKO[kod]}/market_chart",
                                 params={"vs_currency": "usd", "days": gun, "interval": "daily"},
                                 headers=basliklar, timeout=20)
            if yanit.status_code == 200:
                return [p[1] for p in yanit.json()["prices"]]
            _gunluk_kayit(f"{kod} coingecko: {yanit.status_code} {yanit.text[:200]}")
        except Exception as e:
            _gunluk_kayit(f"{kod} coingecko: {e}")

    mesaj(f"Uyari: {kod} fiyatlari alinamadi, grafiksiz devam ediliyor.")
    return None


def fiyat_yaz(deger, on):
    if deger >= 1000:
        metin = f"{deger:,.0f}"
    elif deger >= 10:
        metin = f"{deger:,.2f}"
    else:
        metin = f"{deger:,.4f}"
    return on + metin


# ---------------------------------------------------------------- zamanlama

def zamanlamayi_hesapla(sahneler, hiza, toplam_sure):
    """Her sahnenin baslangici ve altyazi parcalari."""
    harfler, baslar, bitisler = hiza["harfler"], hiza["baslar"], hiza["bitisler"]

    kelimeler, mevcut = [], None
    for i, h in enumerate(harfler):
        if h.isspace():
            if mevcut:
                kelimeler.append(mevcut)
                mevcut = None
            continue
        if mevcut is None:
            mevcut = {"yazi": "", "bas": baslar[i], "bit": bitisler[i]}
        mevcut["yazi"] += h
        mevcut["bit"] = bitisler[i]
    if mevcut:
        kelimeler.append(mevcut)

    # Sahne baslangiclari (metin " " ile birlestirildi)
    sahne_baslari, konum = [], 0
    for s in sahneler:
        sahne_baslari.append(0.0 if konum == 0 else baslar[min(konum, len(baslar) - 1)])
        konum += len(s["konusma"]) + 1
    sahne_bitisleri = sahne_baslari[1:] + [toplam_sure]

    # Altyazi parcalari (en fazla 3 kelime)
    ham, parca = [], []
    for k in kelimeler:
        parca.append(k)
        uzunluk = sum(len(x["yazi"]) for x in parca)
        if len(parca) >= 3 or uzunluk >= 16 or k["yazi"][-1] in ".,?!:;":
            ham.append(parca)
            parca = []
    if parca:
        ham.append(parca)
    parcalar = []
    for i, p in enumerate(ham):
        p_bit = ham[i + 1][0]["bas"] if i + 1 < len(ham) else toplam_sure
        parcalar.append({"kelimeler": p, "bas": p[0]["bas"], "bit": p_bit})

    return sahne_baslari, sahne_bitisleri, parcalar


# ---------------------------------------------------------------- cizim

# ---------------------------------------------------------------- arka plan videolari (Pixabay)

def pixabay_anahtari():
    yol = os.path.join(KLASOR, "pixabay.txt")
    if not os.path.exists(yol):
        return None
    with open(yol, encoding="utf-8-sig") as f:
        return f.read().strip() or None


def _kullanilanlar_yolu():
    return os.path.join(KLASOR, "kullanilan_videolar.json")


def _kullanilanlar():
    try:
        with open(_kullanilanlar_yolu(), encoding="utf-8") as f:
            return set(json.load(f))
    except Exception:
        return set()


def _kullanilan_ekle(vid):
    k = _kullanilanlar()
    k.add(vid)
    with open(_kullanilanlar_yolu(), "w", encoding="utf-8") as f:
        json.dump(sorted(k, key=str), f)


_ARAMA_ONBELLEK = {}
_KOTU_VIDEOLAR = set()
try:  # elle isaretlenen konu disi gorseller (kotu_gorseller.json: [id, ...]) asla kullanilmaz
    _KOTU_VIDEOLAR |= set(json.load(open(os.path.join(KLASOR, "kotu_gorseller.json"), encoding="utf-8")))
except Exception:
    pass
EN_AZ_PARLAKLIK = 55   # 0-255; bundan karanlik videolar kullanilmaz
# Sorguda acikca istenmedikce bu etiketli videolar kullanilmaz
YASAK_ETIKETLER = {"bitcoin", "crypto", "cryptocurrency", "blockchain", "rupee",
                   "rupees", "yen", "yuan", "ruble", "pound", "pounds", "dinar", "peso", "baht",
                   "dirham", "riyal", "naira", "shekel", "forint", "zloty",
                   "koruna", "krone", "kronor", "india", "indian", "poland", "polish", "grosz", "groszy", "pln",
                   "australian", "australia", "canadian", "aud", "cad", "costume", "vintage", "retro",
                   "dance", "dancing", "dancer", "escalator", "pushpin", "pushpins", "thumbtack", "thumbtacks",
                   "carnival", "halloween", "fur", "traffic", "nightlife", "night", "darkness",
                   "vaccine", "covid", "coronavirus", "virus", "syringe", "injection", "medical", "medicine",
                   "hospital", "pandemic", "mask", "snow", "winter", "cartoon", "animation", "animated",
                   "illustration", "anime", "drawing", "korea", "korean", "seoul", "chinese", "china",
                   "makeup", "cosmetics", "lipstick", "military", "soldier", "war", "protest", "funeral",
                   # konu disi: hayvan, ciftlik, doga, dekor (asla finans konusu degil)
                   "livestock", "sheep", "lamb", "lambs", "goat", "cow", "cattle", "horse", "pig", "chicken",
                   "farm", "farmland", "pasture", "meadow", "grazing", "grass", "animal", "animals", "pet",
                   "dog", "cat", "puppy", "kitten", "bird", "fish", "insect", "butterfly", "flower", "flowers",
                   "garden", "forest", "mountain", "waterfall", "beach", "sunset", "lantern", "lanterns",
                   "lamp", "ornament", "ornaments", "decoration", "decorations", "festival", "christmas",
                   "wedding", "baby", "child", "children", "kids", "cooking", "food", "kitchen", "pizza",
                   "burger", "coffee", "candle", "fireworks", "party", "celebration", "yoga", "gym",
                   # doga/manzara: finans videosunda asla (nehir kenari "bank" etiketi gol/nehir getiriyordu)
                   "lake", "river", "riverbank", "lakeside", "shore", "shoreline", "sea", "ocean", "water", "pond",
                   "nature", "landscape", "scenery", "tree", "trees", "wood", "woods", "jungle", "field", "fields",
                   "countryside", "rural", "wildlife", "plant", "plants", "leaf", "leaves", "moss", "fog", "mist",
                   "wax", "flame", "fire", "bonfire", "silhouette", "sunrise", "dawn", "dusk", "clouds", "island",
                   "valley", "hill", "hills", "mountains", "autumn", "spring", "summer", "rain", "storm",
                   "poker", "casino", "gambling", "gamble", "playing", "dice", "tarot", "joker", "game", "games",
                   "lottery", "jackpot", "slot", "roulette"}


def kare_parlakliklari(video_yolu, saniyeler):
    """Verilen saniyelerdeki karelerin ortalama parlakligi (0-255)."""
    sonuc = []
    for t in saniyeler:
        r = subprocess.run([ffmpeg_yolu(), "-loglevel", "error", "-ss", f"{t:.2f}", "-i", video_yolu,
                            "-frames:v", "1", "-vf", "scale=48:85", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                           capture_output=True)
        if r.returncode == 0 and r.stdout:
            sonuc.append(sum(r.stdout) / len(r.stdout))
        else:
            sonuc.append(None)
    return sonuc


def video_parlakligi(yol):
    degerler = [d for d in kare_parlakliklari(yol, [0.5, 2.0, 4.0]) if d is not None]
    return sum(degerler) / len(degerler) if degerler else None


_DOLGU = {"a", "an", "the", "of", "and", "on", "in", "with", "close", "up", "for", "to"}


def _kok(k):
    for ek in ("ies", "es", "s"):
        if k.endswith(ek) and len(k) - len(ek) >= 3:
            return k[:-len(ek)] + ("y" if ek == "ies" else "")
    return k


def etiket_uyar(arama, etiketler):
    """Arama kelimelerinin etiketlerde TAM KELIME olarak gecip gecmedigini kontrol eder.
    (Eskiden 'stock' kelimesi 'livestock' icinde de eslesiyordu -> otlayan kuzu videosu.)"""
    kelimeler = [k for k in arama.lower().split() if k not in _DOLGU and len(k) >= 3]
    if not kelimeler:
        return True
    etiket_kelimeleri = {_kok(t) for e in etiketler.lower().split(",") for t in e.split()}
    eslesen = sum(1 for k in kelimeler if _kok(k) in etiket_kelimeleri)
    return eslesen >= len(kelimeler)   # SIKI: aramadaki TUM kelimeler etikette olmali (eskiden biri eksik olabilirdi)


# Aramada insan istenmediyse insan agirlikli fotograf/video kullanilmaz (konu disi "kirmizi kazakli kadin" vb.)
INSAN_ETIKETLERI = {"woman", "women", "girl", "man", "men", "boy", "people", "person", "portrait", "model", "face",
                    "smile", "smiling", "happy", "lady", "female", "male", "couple", "family", "student", "teenager",
                    "child", "kid", "kids", "young", "adult", "beautiful", "pretty", "fashion", "lifestyle"}
INSAN_ISTENDI = {"businessman", "businessmen", "businesswoman", "people", "person", "man", "woman", "worker", "workers",
                 "team", "handshake", "cashier", "employee", "customer", "trader", "banker", "meeting", "thinking",
                 "shoppers", "hand", "hands", "holding", "paying", "counting", "typing", "signing",
                 "office", "business", "boardroom", "corporate", "deal", "agreement", "negotiation", "working",
                 "teamwork", "partners", "executive", "manager", "colleagues", "discussion", "conference",
                 "presentation", "interview", "contract", "teller", "clerk", "agent"}


def _insan_fazla(arama, etiketler):
    a = set(arama.lower().split())
    if a & INSAN_ISTENDI:
        return False
    return bool({k for e in etiketler.lower().split(",") for k in e.split()} & INSAN_ETIKETLERI)


def _cesitle(liste, sinif, n=12):
    """Ayni siniftaki (alakali + yeni/kullanilmis) ilk n adayi karistirir: hep ayni en populer klip secilmesin."""
    import random
    cikti, i = [], 0
    while i < len(liste):
        j = i
        while j < len(liste) and sinif(liste[j]) == sinif(liste[i]):
            j += 1
        blok = liste[i:j]
        ust, alt = blok[:n], blok[n:]
        random.shuffle(ust)
        cikti += ust + alt
        i = j
    return cikti


def _ilk_etikette(arama, etiketler, n=5):
    """Aramanin kelimeleri etiket listesinin ILK n kelimesinde mi? (yuklenen kisi en alakali etiketi basa yazar)"""
    kel = [_kok(k) for k in arama.lower().split() if k not in _DOLGU and len(k) >= 3]
    ilk = {_kok(t) for e in etiketler.lower().split(",")[:n] for t in e.split()}
    return bool(kel) and all(k in ilk for k in kel)


# Grafik/borsa aramalarinda grafik videolari neredeyse hep "bitcoin/crypto" etiketli gelir; goruntu yine bir grafiktir
GRAFIK_KELIMELERI = {"chart", "charts", "graph", "graphs", "candlestick", "trading", "trader", "stock", "market"}
GRAFIKTE_SERBEST = {"bitcoin", "crypto", "cryptocurrency", "blockchain"}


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


def _yasakli(arama, etiketler):
    if not finans_etiketi_var(etiketler):
        return True
    kelimeler = {k for e in etiketler.lower().split(",") for k in e.split()}
    kelimeler |= {_kok(k) for k in kelimeler}   # candles -> candle, lakes -> lake
    arama_kelimeleri = set(arama.lower().split())
    arama_kelimeleri |= {_kok(k) for k in arama_kelimeleri}
    yasak = YASAK_ETIKETLER
    if arama_kelimeleri & GRAFIK_KELIMELERI:
        yasak = yasak - GRAFIKTE_SERBEST
    return bool((kelimeler & yasak) - arama_kelimeleri) or _insan_fazla(arama, etiketler)


def _pixabay_ara(tur, arama, anahtar, sayfa=1):
    anahtar_kelime = (tur, arama, sayfa)
    if anahtar_kelime in _ARAMA_ONBELLEK:
        return _ARAMA_ONBELLEK[anahtar_kelime]
    if tur == "video":
        url = "https://pixabay.com/api/videos/"
        params = {"key": anahtar, "q": arama, "per_page": 50, "safesearch": "true", "video_type": "film",
                  "page": sayfa}
    else:
        url = "https://pixabay.com/api/"
        params = {"key": anahtar, "q": arama, "per_page": 50, "safesearch": "true", "image_type": "photo",
                  "min_width": 1000, "page": sayfa}
    try:
        yanit = requests.get(url, params=params, timeout=30)
        if yanit.status_code == 429:  # dakikalik istek siniri: biraz bekleyip bir kez daha dene
            time.sleep(35)
            yanit = requests.get(url, params=params, timeout=30)
        if yanit.status_code != 200:
            _gunluk_kayit(f"pixabay {tur} '{arama}': {yanit.status_code} {yanit.text[:200]}")
            return []
        sonuclar = yanit.json().get("hits", [])
    except Exception as e:
        _gunluk_kayit(f"pixabay {tur} '{arama}': {e}")
        return []
    _ARAMA_ONBELLEK[anahtar_kelime] = sonuclar
    return sonuclar


def _indir(url, yol):
    if os.path.exists(yol) and os.path.getsize(yol) > 10000:
        return True
    r = requests.get(url, timeout=120, headers={"User-Agent": "Mozilla/5.0"})
    if r.status_code != 200:
        return False
    with open(yol, "wb") as f:
        f.write(r.content)
    return True


def foto_klibi_yap(foto_yolu, sure, cikis, yon):
    """Fotografi yavasca kayan/yakinlasan bir video klibine cevirir (Ken Burns)."""
    gw, gy = int(G * 1.08), int(Y * 1.08)
    x = f"(in_w-out_w)*t/{sure:.2f}" if yon % 2 == 0 else f"(in_w-out_w)*(1-t/{sure:.2f})"
    vf = (f"scale={gw}:{gy}:force_original_aspect_ratio=increase,crop={gw}:{gy},"
          f"crop={G}:{Y}:x='{x}':y='(in_h-out_h)/2',fps={FPS},format=yuv420p")
    r = subprocess.run([ffmpeg_yolu(), "-y", "-loglevel", "error", "-loop", "1", "-i", foto_yolu,
                        "-t", f"{sure:.2f}", "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                        cikis], capture_output=True, text=True, errors="ignore")
    if r.returncode != 0:
        _gunluk_kayit("foto klibi hatasi: " + r.stderr[-300:])
        return False
    return True


def ozel_klip(yol, sure, yon):
    """Mustafa'nin kendi hazirladigi gorsel (repo icinde, ornek: ozel/kurye_01.jpg) -> yavas kayan klip."""
    foto = os.path.join(KLASOR, yol)
    if not os.path.exists(foto):
        _gunluk_kayit(f"ozel gorsel bulunamadi: {yol}")
        return None
    klasor = os.path.join(GECICI_KLASOR, "ozel")
    os.makedirs(klasor, exist_ok=True)
    if yol.lower().endswith((".mp4", ".mov")):
        # Mustafa'nin kendi videosu (sessiz, 1080x1920 hazirlanmis): oldugu gibi kullan. "foto_" oneki -> ilk saniye atlanmaz.
        hedef = os.path.join(klasor, "foto_" + os.path.splitext(os.path.basename(yol))[0] + ".mp4")
        if not os.path.exists(hedef):
            shutil.copyfile(foto, hedef)
        return hedef
    klip = os.path.join(klasor, f"{os.path.basename(yol)}_{int(sure * 10)}.mp4")
    if not os.path.exists(klip) and not foto_klibi_yap(foto, sure + 0.5, klip, yon):
        return None
    return klip


def foto_parlakligi(yol):
    try:
        with Image.open(yol) as im:
            k = im.convert("L").resize((48, 85))
            veri = list(k.getdata())
            return sum(veri) / len(veri)
    except Exception:
        return None


# Bir arama tutmazsa denenecek, ayni konuya uyan alternatif aramalar (gorsel havuzunu genisletir)
SINONIM = {
    "business deal": ["business handshake", "signing contract", "business meeting", "businessmen handshake"],
    "business meeting": ["conference room meeting", "office meeting", "business team meeting", "boardroom meeting"],
    "boardroom meeting": ["conference room meeting", "business meeting", "executives meeting"],
    "office": ["modern office", "office interior", "open space office", "office desk"],
    "office meeting": ["business meeting", "team meeting office", "colleagues office"],
    "business team": ["office team", "business people office", "teamwork office"],
    "contract signing": ["signing contract", "signing documents", "business agreement"],
    "plaza": ["corporate building", "business district", "glass skyscraper", "office skyscraper"],
    "skyscraper": ["glass skyscraper", "office skyscraper", "business district", "corporate building"],
    "business district": ["financial district", "glass skyscraper", "skyscrapers city"],
    "bank interior": ["bank branch", "bank counter", "bank lobby", "bank office"],
    "bank counter": ["bank teller", "bank branch", "bank office"],
    "bank branch": ["bank counter", "bank lobby", "bank building"],
    "atm machine": ["cash withdrawal", "atm cash", "atm card"],
    "euro": ["euro banknotes", "euro cash", "euro money"],
    "euro banknotes": ["euro cash", "euro money", "euro bills"],
    "dollar": ["dollar bills", "us dollars cash", "money dollars"],
    "euro dollar": ["euro and dollar banknotes", "currency bills", "currency exchange"],
    "currency exchange": ["money exchange", "exchange office", "currency bills"],
    "counting money": ["counting cash", "money counting machine", "counting banknotes", "cash bills hands"],
    "money counting machine": ["banknote counter", "counting cash", "counting banknotes"],
    "trading floor": ["stock exchange", "traders screens", "trading desk"],
    "stock exchange": ["trading floor", "stock market screen", "financial district"],
    "credit card payment": ["card payment", "paying credit card", "payment terminal"],
    "payment terminal": ["card payment", "contactless payment", "paying credit card"],
    "cashier payment": ["paying at cashier", "supermarket checkout", "card payment"],
    "price tags": ["supermarket prices", "shopping prices", "price labels"],
    "gold bars": ["gold bullion", "gold ingots", "gold bar stack"],
    "gold coins": ["gold coin", "golden coins money"],
    "gold bullion": ["gold bars", "gold ingots"],
    "money counting": ["counting cash", "cash bills hands", "counting banknotes"],
    "dollar bills": ["dollar banknotes", "us dollars cash", "money dollars"],
    "stock chart": ["stock market graph", "trading graph screen", "financial chart"],
    "stock chart screen": ["stock market graph", "trading screen"],
    "trading charts": ["trading screen", "stock market screen", "candlestick chart"],
    "trader screens": ["trading screen", "trader monitors", "stock trading desk"],
    "stock market crash": ["falling chart", "stock market red", "market decline chart"],
    "falling chart": ["stock market crash", "market decline chart"],
    "businessman thinking": ["thoughtful businessman", "man thinking office", "businessman worried"],
    "thinking businessman": ["thoughtful businessman", "man thinking office", "businessman worried"],
    "businessman": ["man in suit", "executive office", "business meeting"],
    "laptop work": ["working laptop", "typing laptop", "office laptop"],
    "supermarket aisle": ["supermarket shelves", "grocery store", "supermarket shopping"],
    "shopping cart groceries": ["grocery shopping", "supermarket cart", "shopping cart supermarket"],
    "grocery shopping": ["supermarket shopping", "grocery store"],
    "shopping cart": ["supermarket cart", "shopping trolley"],
    "calculator money": ["calculator finance", "calculating budget", "calculator coins"],
    "calculator": ["calculating numbers", "calculator desk"],
    "coins stack": ["stack of coins", "coin stacks", "coins money"],
    "piggy bank": ["piggy bank savings", "saving money coins"],
    "handshake": ["business handshake", "handshake deal", "businessmen handshake"],
    "bank vault": ["vault door", "safe deposit", "bank safe"],
    "city skyline night": ["city skyline", "skyscrapers city", "city lights skyline"],
    "chess king": ["chess strategy", "chess pieces", "chess board"],
    "credit card": ["credit card payment", "card payment", "paying credit card"],
    "bank building": ["financial district", "wall street", "skyscrapers city"],
    "salary": ["paycheck", "receiving salary cash", "counting money"],
    "inflation": ["rising prices", "grocery prices", "price tags"],
    "taxes": ["tax paperwork", "tax form calculator"],
    "investing": ["investor chart", "stock market investing"],
    "wallet": ["empty wallet", "wallet money", "wallet cash"],
    "luxury car": ["sports car", "expensive car", "luxury sedan"],
    "luxury house": ["luxury villa", "modern mansion", "luxury home"],
    "office workers": ["office team", "business team office", "people working office"],
    "city skyscrapers": ["skyscrapers", "city skyline", "downtown buildings"],
    "money": ["cash", "banknotes", "dollar bills"],
    "shopping bags": ["shopping mall", "people shopping", "shopping center"],
    "stock chart down": ["stock market crash", "falling chart", "market decline chart"],
    "stock chart growth": ["stock market growth", "rising chart", "growth chart"],
    "red stock chart": ["falling chart", "market decline chart"],
    "loan contract": ["contract signing", "signing documents", "paperwork signing"],
}


def sinonimler(arama):
    q = f" {arama.lower().strip()} "
    sonuc = []
    for anahtar, alts in SINONIM.items():
        if f" {anahtar} " in q:
            for a in alts:
                if a not in sonuc:
                    sonuc.append(a)
    return sonuc


def arama_katmanlari(aramalar):
    """Sirayla denenecek aramalar: 1) sahnenin kendi aramalari, 2) ayni konuya uyan alternatifler,
    3) kelime azaltilmis (en az 2 kelime) hali. Konudan sapma artar, o yuzden en sona."""
    if isinstance(aramalar, str):
        aramalar = [aramalar]
    aramalar = [a for a in aramalar if a]
    sonuc = []

    def ekle(a):
        if a and a not in sonuc:
            sonuc.append(a)
    for a in aramalar:
        ekle(a)
    for a in aramalar:
        for sn in sinonimler(a):
            ekle(sn)
    for a in aramalar:
        k = a.split()
        for n in range(len(k) - 1, 1, -1):
            ekle(" ".join(k[:n]))
    return sonuc


_TUR_SAYAC = [0]   # onayli kutuphanede hareketli video / foto sirayla (yaklasik %50-%50)


def _onayli_bul(aramalar, gerekli_sure, bu_videoda):
    """ONCE onayli kutuphaneden (sahne_kutuphane.json, Claude'un gozle kontrol ettigi gorseller)."""
    try:
        import random
        import sahne_kutuphane as sk
        adaylar = sk.onayli_adaylar(aramalar)
    except Exception as e:
        _gunluk_kayit(f"onayli kutuphane okunamadi: {e}")
        return None
    if not adaylar:
        return None
    anahtar = pixabay_anahtari()
    if not anahtar:
        return None
    eski = _kullanilanlar()

    def ad(x):  # kullanilan/bu_videoda kayit bicimi: video int, foto "f123"
        return int(x[1:]) if x[0] == "v" else x
    uygun = [x for x in adaylar if ad(x) not in bu_videoda and int(x[1:]) not in _KOTU_VIDEOLAR
             and x not in _KOTU_VIDEOLAR]
    yeni = [x for x in uygun if ad(x) not in eski]
    kullanilmis = [x for x in uygun if ad(x) in eski]
    random.shuffle(yeni)
    random.shuffle(kullanilmis)
    # Mustafa karari: hareketli video ve fotograf YAKLASIK ESIT oranda. Sirayla video, foto, video, foto...
    tercih = "v" if _TUR_SAYAC[0] % 2 == 0 else "f"

    sirali = ([x for x in yeni if x[0] == tercih] + [x for x in kullanilmis if x[0] == tercih] +
              [x for x in yeni if x[0] != tercih] + [x for x in kullanilmis if x[0] != tercih])
    yeni, kullanilmis = sirali, []
    _TUR_SAYAC[0] += 1
    onbellek = os.path.join(GECICI_KLASOR, "pixabay")
    os.makedirs(onbellek, exist_ok=True)
    for x in (yeni + kullanilmis)[:8]:
        no = int(x[1:])
        try:
            if x[0] == "v":
                hits = requests.get("https://pixabay.com/api/videos/", params={"key": anahtar, "id": no},
                                    timeout=30).json().get("hits", [])
                if not hits:
                    continue
                secim = None
                for boy in ["large", "medium", "small"]:
                    v = (hits[0].get("videos") or {}).get(boy) or {}
                    if v.get("url") and 0 < v.get("size", 0) < 40_000_000:
                        secim = v
                        break
                if not secim:
                    continue
                yol = os.path.join(onbellek, f"{no}.mp4")
                if not _indir(secim["url"], yol):
                    continue
                p = video_parlakligi(yol)
                if p is not None and p < EN_AZ_PARLAKLIK:
                    continue
                bu_videoda.add(no)
                _kullanilan_ekle(no)
                return yol
            hits = requests.get("https://pixabay.com/api/", params={"key": anahtar, "id": no},
                                timeout=30).json().get("hits", [])
            if not hits:
                continue
            url = hits[0].get("largeImageURL") or hits[0].get("webformatURL")
            foto = os.path.join(onbellek, f"foto_{no}.jpg")
            if not url or not _indir(url, foto):
                continue
            klip = os.path.join(onbellek, f"foto_{no}_{int(gerekli_sure * 10)}.mp4")
            if not os.path.exists(klip) and not foto_klibi_yap(foto, gerekli_sure + 0.5, klip, no):
                continue
            bu_videoda.add(x)
            _kullanilan_ekle(x)
            return klip
        except Exception as e:
            _gunluk_kayit(f"onayli gorsel {x}: {e}")
    return None


def arka_plan_bul_liste(aramalar, gerekli_sure, bu_videoda):
    """Once ONAYLI kutuphane, sonra TUM aramalarda hareketli video, olmazsa fotograf."""
    k = _onayli_bul([aramalar] if isinstance(aramalar, str) else aramalar, gerekli_sure, bu_videoda)
    if k:
        return k
    katmanlar = arama_katmanlari(aramalar)
    for yeni in (True, False):   # once HIC KULLANILMAMIS gorseller (cesitlilik), olmazsa eskiler
        for a in katmanlar:
            k = _arka_plan_bul(a, gerekli_sure, bu_videoda, "video", yeni)
            if k:
                return k
        for a in katmanlar:
            k = _arka_plan_bul(a, gerekli_sure, bu_videoda, "foto", yeni)
            if k:
                return k
    return None


def arka_plan_bul(arama, gerekli_sure, bu_videoda):
    """Tek aramayla (genel yedek gorseller icin) video, yoksa foto."""
    return arka_plan_bul_liste([arama], gerekli_sure, bu_videoda)


def _video_adaylari(arama, anahtar, bu_videoda):
    """Etiketi uyan, yasakli etiketi olmayan videolar. Az cikarsa 2. sayfaya da bakilir."""
    adaylar = []
    for sayfa in (1, 2, 3):
        for h in _pixabay_ara("video", arama, anahtar, sayfa):
            if (etiket_uyar(arama, h.get("tags", "")) and not _yasakli(arama, h.get("tags", ""))
                    and h["id"] not in _KOTU_VIDEOLAR and h["id"] not in bu_videoda
                    and h["id"] not in {a["id"] for a in adaylar}):
                adaylar.append(h)
        if len(adaylar) >= 10:
            break
    return adaylar


def _arka_plan_bul(arama, gerekli_sure, bu_videoda, mod="her_ikisi", yeni_zorunlu=False):
    """Konuya uygun arka plan: once etiketi eslesen video, yoksa hareketlendirilmis fotograf."""
    anahtar = pixabay_anahtari()
    if not anahtar or not arama:
        return None
    onbellek = os.path.join(GECICI_KLASOR, "pixabay")
    os.makedirs(onbellek, exist_ok=True)
    eski = _kullanilanlar()

    # 1) Video
    videolar = _video_adaylari(arama, anahtar, bu_videoda) if mod in ("video", "her_ikisi") else []
    if yeni_zorunlu:
        videolar = [h for h in videolar if h["id"] not in eski]
    videolar.sort(key=lambda h: (not _ilk_etikette(arama, h.get("tags", "")), h["id"] in eski,
                                 -(h.get("downloads", 0) + 20 * h.get("likes", 0))))
    videolar = _cesitle(videolar, lambda h: (not _ilk_etikette(arama, h.get("tags", "")), h["id"] in eski))
    for h in videolar[:5]:
        secim = None
        for boy in ["large", "medium", "small"]:
            v = (h.get("videos") or {}).get(boy) or {}
            if v.get("url") and 0 < v.get("size", 0) < 40_000_000:
                secim = v
                break
        if not secim:
            continue
        yol = os.path.join(onbellek, f"{h['id']}.mp4")
        try:
            if not _indir(secim["url"], yol):
                continue
            parlaklik = video_parlakligi(yol)
            if parlaklik is not None and parlaklik < EN_AZ_PARLAKLIK:
                _KOTU_VIDEOLAR.add(h["id"])
                _gunluk_kayit(f"karanlik video atlandi {h['id']} ({parlaklik:.0f}) '{arama}'")
                continue
            bu_videoda.add(h["id"])
            _kullanilan_ekle(h["id"])
            return yol
        except Exception as e:
            _gunluk_kayit(f"pixabay video indirme {h['id']}: {e}")

    # 2) Fotograf (hareketlendirilmis)
    if mod == "video":
        return None
    fotolar = [h for h in _pixabay_ara("foto", arama, anahtar)
               if etiket_uyar(arama, h.get("tags", "")) and not _yasakli(arama, h.get("tags", ""))
               and ("f" + str(h["id"])) not in bu_videoda and h["id"] not in _KOTU_VIDEOLAR]
    # Yatay fotograflar dikey ekranda cok buyutulup bulaniklasiyor: once dikey olanlar
    dikey = [h for h in fotolar if h.get("imageHeight", 0) >= h.get("imageWidth", 1) * 1.1]
    if dikey:
        fotolar = dikey
    else:
        fotolar = [h for h in fotolar if h.get("imageHeight", 0) >= h.get("imageWidth", 1) * 0.75]
    if yeni_zorunlu:
        fotolar = [h for h in fotolar if ("f" + str(h["id"])) not in eski]
    fotolar.sort(key=lambda h: (not _ilk_etikette(arama, h.get("tags", "")), "f" + str(h["id"]) in eski,
                                -(h.get("downloads", 0) + 20 * h.get("likes", 0))))
    fotolar = _cesitle(fotolar, lambda h: (not _ilk_etikette(arama, h.get("tags", "")), "f" + str(h["id"]) in eski))
    for h in fotolar[:6]:
        url = h.get("largeImageURL") or h.get("webformatURL")
        if not url:
            continue
        foto = os.path.join(onbellek, f"foto_{h['id']}.jpg")
        try:
            if not _indir(url, foto):
                continue
            parlaklik = foto_parlakligi(foto)
            if parlaklik is not None and parlaklik < EN_AZ_PARLAKLIK:
                _KOTU_VIDEOLAR.add(h["id"])
                continue
            klip = os.path.join(onbellek, f"foto_{h['id']}_{int(gerekli_sure * 10)}.mp4")
            if not os.path.exists(klip) and not foto_klibi_yap(foto, gerekli_sure + 0.5, klip, h["id"]):
                continue
            bu_videoda.add("f" + str(h["id"]))
            _kullanilan_ekle("f" + str(h["id"]))
            return klip
        except Exception as e:
            _gunluk_kayit(f"pixabay foto {h['id']}: {e}")
    _gunluk_kayit(f"uygun gorsel bulunamadi: '{arama}'")
    return None


def arka_plan_videosu_yap(sahne_videolari, sureler, cikis, kanal_kodu="finans"):
    """Sahne videolarini 1080x1920 kesip, karartip art arda ekler."""
    girdiler, filtreler = [], []
    for i, (yol, sure) in enumerate(zip(sahne_videolari, sureler)):
        if yol:
            atla = 0.0 if os.path.basename(yol).startswith("foto_") else 1.0
            girdiler += ["-stream_loop", "-1", "-i", yol]
            filtreler.append(
                f"[{i}:v]scale={G}:{Y}:force_original_aspect_ratio=increase,crop={G}:{Y},"
                f"setsar=1,fps={FPS},trim=start={atla}:duration={sure:.3f},setpts=PTS-STARTPTS,"
                f"eq=brightness=-0.10:saturation=0.85:contrast=1.05,{PALET[kanal_kodu]['ton']}[v{i}]")
        else:
            girdiler += ["-f", "lavfi", "-i", f"color=c={PALET[kanal_kodu]['hex']}:s={G}x{Y}:r={FPS}:d={sure:.3f}"]
            filtreler.append(f"[{i}:v]setsar=1,fps={FPS},trim=duration={sure:.3f},setpts=PTS-STARTPTS[v{i}]")
    birlestir = "".join(f"[v{i}]" for i in range(len(sureler)))
    filtreler.append(f"{birlestir}concat=n={len(sureler)}:v=1:a=0[cikis]")
    komut = [ffmpeg_yolu(), "-y", "-loglevel", "error"] + girdiler + [
        "-filter_complex", ";".join(filtreler), "-map", "[cikis]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", cikis]
    sonuc = subprocess.run(komut, capture_output=True, text=True, errors="ignore")
    if sonuc.returncode != 0:
        mesaj("Uyari: arka plan videosu yapilamadi, sade arka plan kullaniliyor.")
        _gunluk_kayit("arka plan hatasi: " + sonuc.stderr[-800:])
        return None
    return cikis


# ---------------------------------------------------------------- cizim

def vurgulu_kelimeler(yazi):
    """'*kelime*' isaretli kelimeler vurgulu. [(kelime, vurgulu_mu), ...]"""
    sonuc, vurgu = [], False
    for k in yazi.split():
        bas = k.startswith("*")
        if bas:
            vurgu = True
            k = k[1:]
        son = k.endswith("*") or k.rstrip(".,?!:;").endswith("*")
        if son:
            k = k.replace("*", "")
        sonuc.append((k, vurgu))
        if son:
            vurgu = False
    return sonuc


class Cizici:
    def __init__(self, kanal, kanal_kodu):
        self.k = kanal
        self.kod = kanal_kodu
        self.renk = kanal["renk"]
        self.p = PALET[kanal_kodu]
        self.golge = self._golge_yap()
        self.ust = self._ust_yap()

    def _golge_yap(self):
        """Yazilar okunsun diye ust ve alt kisimlari karartan katman."""
        katman = Image.new("RGBA", (G, Y), (0, 0, 0, 0))
        d = ImageDraw.Draw(katman)
        for y in range(Y):
            if y < 420:
                a = int(170 * (1 - y / 420)) + 60
            elif y > 1250:
                a = int(60 + 175 * min(1, (y - 1250) / 400))
            else:
                a = 60
            d.line([(0, y), (G, y)], fill=self.p["golge"] + (a,))
        return katman

    def _ust_yap(self):
        katman = Image.new("RGBA", (G, 300), (0, 0, 0, 0))
        d = ImageDraw.Draw(katman)
        d.rounded_rectangle([90, 150, 180, 240], radius=22, fill=self.renk)
        d.line([(106, 218), (126, 200), (141, 209), (164, 177)], fill=self.p["zemin"], width=9, joint="curve")
        d.line([(148, 175), (166, 175), (166, 193)], fill=self.p["zemin"], width=9, joint="curve")
        d.text((205, 195), self.k["ad"], font=font(54), fill=YAZI, anchor="lm",
               stroke_width=4, stroke_fill=self.p["kontur"])
        return katman

    # --- sahne katmanlari (bir kere cizilir)
    def yazi_karti(self, yazi, ilk):
        """Buyuk yazi; *vurgulu* kelimeler renkli kutu icinde."""
        katman = Image.new("RGBA", (G, 900), (0, 0, 0, 0))
        d = ImageDraw.Draw(katman)
        kelimeler = vurgulu_kelimeler(yazi)
        boyut = 128 if ilk else 104
        while True:
            f = font(boyut)
            bosluk = d.textlength(" ", font=f)
            satirlar, satir, gen = [], [], 0
            for k, v in kelimeler:
                if k == "|":   # zorunlu satir sonu
                    if satir:
                        satirlar.append(satir)
                    satir, gen = [], 0
                    continue
                w = d.textlength(k, font=f)
                ek = w if not satir else gen + bosluk + w
                if satir and ek > G - 180:
                    satirlar.append(satir)
                    satir, gen = [(k, v, w)], w
                else:
                    satir.append((k, v, w))
                    gen = ek
            if satir:
                satirlar.append(satir)
            if len(satirlar) <= 5 or boyut <= 64:
                break
            boyut -= 6
        sy = int(boyut * 1.22)
        y0 = (900 - sy * len(satirlar)) // 2
        for i, satir in enumerate(satirlar):
            x = 90
            y = y0 + i * sy
            for k, v, w in satir:
                if v:
                    # Ust noktali/cizgili harfler (İ Ü Ö Ğ) kutunun disina tasmasin
                    ust = -0.02 if any(c in k for c in "İÜÖĞ") else 0.12
                    d.rounded_rectangle([x - 14, y + int(boyut * ust), x + w + 14, y + int(boyut * 1.14)],
                                        radius=14, fill=self.renk)
                    d.text((x, y), k, font=f, fill=self.p["zemin"])
                else:
                    d.text((x, y), k, font=f, fill=YAZI, stroke_width=6, stroke_fill=self.p["kontur"])
                x += w + bosluk
        return katman

    def grafik_bilgisi(self, sahne):
        kod = sahne.get("grafik")
        if not kod or kod not in GRAFIKLER:
            return None
        fiyatlar = fiyatlari_getir(kod)
        if not fiyatlar or len(fiyatlar) < 5:
            return None
        bilgi = GRAFIKLER[kod]
        baslik = Image.new("RGBA", (G, 220), (0, 0, 0, 0))
        d = ImageDraw.Draw(baslik)
        f = font(72)
        for i, s in enumerate(satirlara_bol(d, sahne["ekran"].replace("*", ""), f, G - 180)[:2]):
            d.text((90, 20 + i * 86), s, font=f, fill=YAZI, stroke_width=5, stroke_fill=self.p["kontur"])
        return {
            "fiyatlar": fiyatlar,
            "etiket": bilgi[self.kod],
            "on": bilgi["on"],
            "degisim": (fiyatlar[-1] / fiyatlar[0] - 1) * 100,
            "baslik": baslik,
            "donem": "3 ay" if self.k["turkce"] else "3 months",
        }

    # --- her kare (seffaf katman; arka plan videonun ustune biner)
    def kare(self, t, sahne_no, sahne_t, sahne_sure, sahne, sahne_katman, grafik, parca, toplam_sure):
        img = self.golge.copy()
        img.alpha_composite(self.ust, (0, 0))

        # Ilk kare tam gorunsun (kapak): ilk sahnede giris animasyonu yok
        giris = 1.0 if sahne_no == 0 else yumusak(sahne_t / 0.3)
        if grafik:
            self._grafik_ciz(img, grafik, sahne_t, giris)
        elif sahne.get("sayac"):
            self._sayac_ciz(img, sahne, sahne_t, giris)
        else:
            nabiz = 1 + 0.04 * min(1, sahne_t / max(sahne_sure, 0.1))
            olcek = (0.88 + 0.12 * giris) * nabiz
            w, h = sahne_katman.size
            k = sahne_katman.resize((int(w * olcek), int(h * olcek)), Image.BILINEAR)
            k = saydamlik(k, giris)
            x = (G - k.size[0]) // 2
            y = 300 + (900 - k.size[1]) // 2 - int(50 * (1 - giris))
            img.alpha_composite(k, (max(x, 0), y))

        d = ImageDraw.Draw(img)
        if parca:
            self._altyazi_ciz(d, parca, t)

        # Ilerleme cubugu yok: Shorts/Reels'in kendi cubugu var
        return img

    def _sayac_ciz(self, img, sahne, sahne_t, giris):
        s = sahne["sayac"]
        d = ImageDraw.Draw(img)
        baslik = sahne.get("ekran", "").replace("*", "")
        f = font(76)
        for i, satir in enumerate(satirlara_bol(d, baslik, f, G - 180)[:2]):
            d.text((G // 2, 470 + i * 92), satir, font=f, fill=YAZI, anchor="mm",
                   stroke_width=6, stroke_fill=self.p["kontur"])
        ilerleme = yumusak((sahne_t - 0.2) / 1.3)
        deger = s["bas"] + (s["bit"] - s["bas"]) * ilerleme
        ondalik = s.get("ondalik", 0)
        sayi = f"{deger:,.{ondalik}f}".replace(",", ".") if self.k["turkce"] else f"{deger:,.{ondalik}f}"
        yazi = f"{s.get('on', '')}{sayi}{s.get('son', '')}"
        boyut = 230
        while d.textlength(yazi, font=font(boyut)) > G - 140 and boyut > 90:
            boyut -= 10
        renk = self.renk if s["bit"] >= s["bas"] else KIRMIZI
        olcek_renk = renk + (int(255 * giris),)
        d.text((G // 2, 860), yazi, font=font(boyut), fill=olcek_renk, anchor="mm",
               stroke_width=10, stroke_fill=self.p["kontur"])
        if s.get("etiket"):
            d.text((G // 2, 1040), s["etiket"], font=font(56), fill=YAZI, anchor="mm",
                   stroke_width=5, stroke_fill=self.p["kontur"])

    def _grafik_ciz(self, img, g, sahne_t, giris):
        img.alpha_composite(saydamlik(g["baslik"], giris), (0, 330 + int(30 * (1 - giris))))
        katman = Image.new("RGBA", (G, Y), (0, 0, 0, 0))
        d = ImageDraw.Draw(katman, "RGBA")  # yari saydam dolgu altindaki paneli silmesin
        x0, y0, x1, y1 = 90, 560, G - 90, 1250
        d.rounded_rectangle([x0, y0, x1, y1], radius=36, fill=self.p["panel"] + (255,), outline=self.p["cerceve"], width=2)
        artis = g["degisim"] >= 0
        cizgi = self.renk if artis else KIRMIZI
        d.text((x0 + 40, y0 + 40), g["etiket"], font=font(38, kalin=False), fill=SOLUK)
        d.text((x0 + 40, y0 + 90), fiyat_yaz(g["fiyatlar"][-1], g["on"]), font=font(76), fill=YAZI)
        rozet = f"{'+' if artis else ''}{g['degisim']:.1f}%  ·  {g['donem']}"
        rf = font(32)
        rw = d.textlength(rozet, font=rf)
        d.rounded_rectangle([x1 - 40 - rw - 36, y0 + 44, x1 - 40, y0 + 100], radius=28,
                            fill=karistir(cizgi, self.p["panel"], 0.22))
        d.text((x1 - 40 - rw - 18, y0 + 72), rozet, font=rf, fill=cizgi, anchor="lm")
        f = g["fiyatlar"]
        en_az, en_cok = min(f), max(f)
        aralik = (en_cok - en_az) or 1
        gx0, gy0, gx1, gy1 = x0 + 40, y0 + 230, x1 - 40, y1 - 50
        noktalar = [(gx0 + (gx1 - gx0) * i / (len(f) - 1),
                     gy1 - (gy1 - gy0) * (v - en_az) / aralik) for i, v in enumerate(f)]
        son = max(2, int(len(noktalar) * yumusak((sahne_t - 0.15) / 1.4)))
        gorunen = noktalar[:son]
        dolgu = Image.new("RGBA", (G, Y), (0, 0, 0, 0))
        ImageDraw.Draw(dolgu).polygon([(gorunen[0][0], gy1)] + gorunen + [(gorunen[-1][0], gy1)],
                                      fill=cizgi + (45,))
        katman.alpha_composite(dolgu)
        d = ImageDraw.Draw(katman)
        d.line(gorunen, fill=cizgi + (255,), width=7, joint="curve")
        px, py = gorunen[-1]
        d.ellipse([px - 13, py - 13, px + 13, py + 13], fill=cizgi + (255,))
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=self.p["panel"] + (255,))
        img.alpha_composite(saydamlik(katman, giris))

    def _altyazi_ciz(self, d, parca, t):
        turkce = self.k["turkce"]
        boyut = 88
        yazilar = [buyuk_harf(k["yazi"], turkce) for k in parca["kelimeler"]]
        while True:
            f = font(boyut)
            bosluk = d.textlength(" ", font=f)
            genislikler = [d.textlength(y, font=f) for y in yazilar]
            toplam = sum(genislikler) + bosluk * (len(yazilar) - 1)
            if toplam <= G - 140 or boyut <= 50:
                break
            boyut -= 4
        x = (G - toplam) / 2
        kelimeler = parca["kelimeler"]
        for i, (yz, gw) in enumerate(zip(yazilar, genislikler)):
            sonraki = kelimeler[i + 1]["bas"] if i + 1 < len(kelimeler) else parca["bit"]
            aktif = kelimeler[i]["bas"] <= t < sonraki
            d.text((x, 1450), yz, font=f, fill=self.renk if aktif else YAZI,
                   stroke_width=9, stroke_fill=self.p["kontur"], anchor="lm")
            x += gw + bosluk


# ---------------------------------------------------------------- muzik ve ses efektleri

MUZIK_SESI = 0.30          # muzigin temel sesi; konusma basladiginda ayrica otomatik kisilir
EFEKT_SESI = 0.45
VARSAYILAN_MUZIK = {"finans": "gerilim", "money": "merak"}


def kutuphane_indir():
    """indir_gorevi.json'daki muzik ve efektleri indirir (bir kereye mahsus kurulum)."""
    yol = os.path.join(KLASOR, "indir_gorevi.json")
    with open(yol, encoding="utf-8") as f:
        liste = json.load(f)
    kayit_yolu = os.path.join(KLASOR, "kutuphane.json")
    try:
        with open(kayit_yolu, encoding="utf-8") as f:
            kayit = json.load(f)
    except Exception:
        kayit = []
    tamam = 0
    for x in liste:
        klasor = os.path.join(KLASOR, x["tur"], x["grup"])
        os.makedirs(klasor, exist_ok=True)
        hedef = os.path.join(klasor, f"{x['id']}.mp3")
        if not os.path.exists(hedef):
            try:
                r = requests.get(x["src"], timeout=120, headers={"User-Agent": "Mozilla/5.0"})
                if r.status_code != 200 or len(r.content) < 1000:
                    mesaj(f"HATA {x['ad']}: {r.status_code}")
                    continue
                with open(hedef, "wb") as f:
                    f.write(r.content)
            except Exception as e:
                mesaj(f"HATA {x['ad']}: {e}")
                continue
        tamam += 1
        if not any(k["id"] == x["id"] for k in kayit):
            kayit.append({k: x[k] for k in ("tur", "grup", "id", "ad")} | {"kaynak": "Pixabay"})
        mesaj(f"Indirildi: [{x['tur']}/{x['grup']}] {x['ad']}")
    with open(kayit_yolu, "w", encoding="utf-8") as f:
        json.dump(kayit, f, ensure_ascii=False, indent=2)
    os.remove(yol)
    mesaj(f"Kutuphane hazir: {tamam}/{len(liste)} dosya")


def _dosyalar(tur, grup):
    klasor = os.path.join(KLASOR, tur, grup)
    if not os.path.isdir(klasor):
        return []
    return [os.path.join(klasor, f) for f in sorted(os.listdir(klasor))
            if f.lower().endswith((".mp3", ".wav", ".m4a", ".ogg"))]


def muzik_sec(grup):
    """Konunun havasina uygun muzik secer; bir onceki videodakini tekrar etmez."""
    import random
    secenekler = _dosyalar("muzik", grup) or [y for g in ("merak", "gerilim", "haber", "olumlu")
                                              for y in _dosyalar("muzik", g)]
    if not secenekler:
        return None
    son_yol = os.path.join(GECICI_KLASOR, "son_muzik.txt")
    try:
        with open(son_yol, encoding="utf-8") as f:
            son = f.read().strip()
    except Exception:
        son = ""
    farkli = [x for x in secenekler if os.path.basename(x) != son] or secenekler
    secim = random.choice(farkli)
    with open(son_yol, "w", encoding="utf-8") as f:
        f.write(os.path.basename(secim))
    return secim


def efekt_olaylari(sahneler, sahne_baslari):
    """Efektler sadece onemli anlarda: acilis, buyuk rakam/grafik ortaya cikisi,
    ve metinde ozellikle istenen yerler."""
    import random
    olaylar = []

    def ekle(grup, an):
        dosyalar = _dosyalar("efekt", grup)
        if dosyalar:
            olaylar.append((max(0.0, an), random.choice(dosyalar)))

    ekle("vurus", 0.0)
    for i, (s, bas) in enumerate(zip(sahneler, sahne_baslari)):
        if s.get("sayac"):
            ekle("para", bas + 1.5)  # sayac bitince "ka-ching"
        if i > 0 and (s.get("grafik") or s.get("sayac")):
            ekle("vuus", bas - 0.2)
        istenen = s.get("efekt")
        if istenen:
            ekle(istenen, bas + float(s.get("efekt_gecikme", 0.0)))
    return olaylar


def ses_filtresi(muzik_var, olay_sayisi, toplam_sure, ilk_efekt_girdisi):
    """Konusma + otomatik kisilan muzik + efektler."""
    stereo = "aformat=sample_rates=44100:channel_layouts=stereo"
    # Konusma her videoda ayni seviyeye getirilir (bazi seslendirmeler kisik geliyordu)
    parcalar = [f"[2:a]loudnorm=I=-16:TP=-2:LRA=7,aresample=44100,{stereo},apad,asplit=2[ses][yan]"]
    karisim = ["[ses]"]
    if muzik_var:
        parcalar.append(
            f"[3:a]{stereo},volume={MUZIK_SESI},afade=t=in:d=0.8,"
            f"afade=t=out:st={max(0, toplam_sure - 1.6):.2f}:d=1.6[m0]")
        parcalar.append("[m0][yan]sidechaincompress=threshold=0.02:ratio=6:attack=10:release=450[muzik]")
        karisim.append("[muzik]")
    else:
        parcalar.append("[yan]anullsink")
    for k, (an, _) in enumerate(olay_sayisi):
        gecikme = int(an * 1000)
        parcalar.append(f"[{ilk_efekt_girdisi + k}:a]{stereo},volume={EFEKT_SESI},"
                        f"adelay={gecikme}|{gecikme}[e{k}]")
        karisim.append(f"[e{k}]")
    parcalar.append("".join(karisim) + f"amix=inputs={len(karisim)}:duration=first:normalize=0,"
                    "loudnorm=I=-14:TP=-1.5:LRA=9,aresample=44100,alimiter=limit=0.95[a]")
    return ";".join(parcalar)


def cumle_kesimleri(kelimeler, bas, bit, en_az=1.3, en_cok=2.4):
    """Arka plan goruntusunu cumle/virgul bitislerinde degistir; cok uzun kalirsa kelime arasinda."""
    adaylar = [w["bit"] + 0.05 for w in kelimeler
               if bas + en_az < w["bit"] < bit - 1.2 and w["yazi"][-1] in ".,?!:;"]
    kesimler, son = [], bas
    for c in adaylar:
        if c - son >= en_az:
            kesimler.append(c)
            son = c
    # Hala cok uzun parcalar varsa kelime baslangicinda bol
    sinirlar = [bas] + kesimler + [bit]
    sonuc = []
    for x, y in zip(sinirlar, sinirlar[1:]):
        while y - x > en_cok:
            aday = [w["bas"] for w in kelimeler if x + en_az < w["bas"] < min(y - en_az, x + en_cok)]
            if not aday:
                break
            x = aday[-1]
            sonuc.append(x)
        if y != bit:
            sonuc.append(y)
    return sorted(set(sonuc))


# ---------------------------------------------------------------- video

def video_yap(kanal_kodu, metin, ses_yolu, hiza, video_yolu):
    kanal = KANALLAR[kanal_kodu]
    sahneler = metin["sahneler"]
    toplam_sure = ses_suresi(ses_yolu) + 0.7
    sahne_baslari, sahne_bitisleri, parcalar = zamanlamayi_hesapla(sahneler, hiza, toplam_sure)
    sureler = [b - a for a, b in zip(sahne_baslari, sahne_bitisleri)]

    # Arka plan videolari
    mesaj("   arka plan videolari araniyor (Pixabay)...")
    kelimeler = [w for p in parcalar for w in p["kelimeler"]]
    bu_videoda = set()
    _TUR_SAYAC[0] = 0
    parca_yollari, parca_sureleri = [], []
    for s, bas, sure in zip(sahneler, sahne_baslari, sureler):
        if s.get("grafik"):
            aramalar = s.get("gorsel") or GRAFIK_ARKA.get(s.get("grafik"), ["trader screens", "stock chart"])
            if isinstance(aramalar, str):
                aramalar = [aramalar]
            klip = arka_plan_bul_liste(aramalar, sure, bu_videoda)
            parca_yollari.append(klip)
            parca_sureleri.append(sure)
            continue
        aramalar = s.get("gorsel") or []
        if isinstance(aramalar, str):
            aramalar = [aramalar]
        if aramalar and all(isinstance(a, str) and a.startswith("dosya:") for a in aramalar):
            # kendi gorsellerim: sahne suresi gorsel sayisina esit bolunur, sirayla gosterilir
            n_o = len(aramalar)
            for j, a in enumerate(aramalar):
                parca_yollari.append(ozel_klip(a[6:], sure / n_o, j))
                parca_sureleri.append(sure / n_o)
            continue
        sinirlar = [bas] + cumle_kesimleri(kelimeler, bas, bas + sure) + [bas + sure]
        sahne_klipleri = []
        for j, (x, y) in enumerate(zip(sinirlar, sinirlar[1:])):
            # sirasi gelen arama basta, digerleri ve alternatifleri arkasindan
            sirali = [aramalar[(j + k) % len(aramalar)] for k in range(len(aramalar))]
            klip = arka_plan_bul_liste(sirali, y - x, bu_videoda) if sirali else None
            sahne_klipleri.append(klip)
            parca_sureleri.append(y - x)
        bulunan = [k for k in sahne_klipleri if k]
        if not bulunan:  # hic bulunamazsa genel bir finans gorseli
            konu = [a for x in sahneler for a in (x.get("gorsel") or []) if isinstance(a, str)] + list(metin.get("kapak_gorsel") or [])
            for genel in konu + ["stock market chart", "money counting", "bank building", "city skyscrapers", "credit card payment"]:
                k = arka_plan_bul(genel, sure, bu_videoda)
                if k:
                    bulunan = [k]
                    break
        # bos kalan parcalari sahnedeki diger gorsellerle doldur (siyah ekran olmasin)
        for j, k in enumerate(sahne_klipleri):
            parca_yollari.append(k or (bulunan[j % len(bulunan)] if bulunan else None))
    mesaj(f"   {len(set(k for k in parca_yollari if k))} farkli video, {len(parca_yollari)} kesim")
    arka_plan = arka_plan_videosu_yap(parca_yollari, parca_sureleri, os.path.join(GECICI_KLASOR, "arka_plan.mp4"), kanal_kodu)

    # Muzik (konuya gore) ve efektler (sadece onemli anlarda)
    muzik = muzik_sec(metin.get("muzik") or VARSAYILAN_MUZIK.get(kanal_kodu, "merak"))
    olaylar = efekt_olaylari(sahneler, sahne_baslari)
    mesaj(f"   muzik: {os.path.basename(muzik) if muzik else 'yok'}, efekt: {len(olaylar)}")

    c = Cizici(kanal, kanal_kodu)
    katmanlar, grafikler = [], []
    for i, s in enumerate(sahneler):
        g = c.grafik_bilgisi(s)
        grafikler.append(g)
        katmanlar.append(None if (g or s.get("sayac")) else c.yazi_karti(s["ekran"], i == 0))

    if arka_plan:
        arka = ["-i", arka_plan]
    else:
        arka = ["-f", "lavfi", "-i", f"color=c={PALET[kanal_kodu]['hex']}:s={G}x{Y}:r={FPS}:d={toplam_sure:.3f}"]
    komut = [ffmpeg_yolu(), "-y", "-loglevel", "error"] + arka + [
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{G}x{Y}", "-r", str(FPS), "-i", "-",
        "-i", ses_yolu,
    ] + (["-stream_loop", "-1", "-i", muzik] if muzik else ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"])
    for _, efekt in olaylar:
        komut += ["-i", efekt]
    komut += [
        "-filter_complex",
        "[0:v][1:v]overlay=format=auto:shortest=1,format=yuv420p[v];"
        + ses_filtresi(bool(muzik), olaylar, toplam_sure, 4),
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-c:a", "aac", "-b:a", "160k",
        "-t", f"{toplam_sure:.3f}", "-movflags", "+faststart",
        video_yolu,
    ]
    hata_yolu = os.path.join(GECICI_KLASOR, "ffmpeg_hata.txt")
    with open(hata_yolu, "wb") as hata_dosyasi:
        islem = subprocess.Popen(komut, stdin=subprocess.PIPE, stderr=hata_dosyasi)
        kare_sayisi = int(toplam_sure * FPS)
        sahne_no, parca_no = 0, 0
        try:
            for n in range(kare_sayisi):
                t = n / FPS
                while sahne_no + 1 < len(sahneler) and t >= sahne_baslari[sahne_no + 1]:
                    sahne_no += 1
                while parca_no + 1 < len(parcalar) and t >= parcalar[parca_no + 1]["bas"]:
                    parca_no += 1
                parca = parcalar[parca_no] if parcalar and t >= parcalar[0]["bas"] else None
                img = c.kare(t, sahne_no, t - sahne_baslari[sahne_no], sureler[sahne_no],
                             sahneler[sahne_no], katmanlar[sahne_no], grafikler[sahne_no], parca, toplam_sure)
                islem.stdin.write(img.tobytes())
                if n % (FPS * 5) == 0:
                    mesaj(f"   video %{int(100 * n / kare_sayisi)}")
        except BrokenPipeError:
            pass
        islem.stdin.close()
        donus = islem.wait()
    video_yap.grafik_araliklari = [(a, b) for a, b, g in zip(sahne_baslari, sahne_bitisleri, grafikler) if g]
    if donus != 0:
        mesaj("HATA: Video birlestirilemedi:")
        with open(hata_yolu, encoding="utf-8", errors="ignore") as f:
            print(f.read()[-1500:])
        sys.exit(1)


ACIKLAMA_SABLONU = {
    "finans": ("{ozet}\n\n"
               "MGO Finans: piyasalar, para ve yatırım — sade ve anlaşılır.\n"
               "Her gün kısa ve net finans videoları için abone ol.\n\n"
               "⚠️ Bu video sadece eğitim amaçlıdır.\n"
               "Görseller ve müzik: Pixabay. Fiyat verileri: halka açık piyasa verileri.\n\n"
               "{hashtagler}"),
    "money": ("{ozet}\n\n"
              "MGO Money: markets, money & smart moves — explained simply.\n"
              "Subscribe for short, clear finance videos.\n\n"
              "⚠️ For educational purposes only. Not financial advice.\n"
              "Visuals & music: Pixabay. Price data: public market data.\n\n"
              "{hashtagler}"),
}
VARSAYILAN_ETIKETLER = {
    "finans": ["finans", "ekonomi", "para", "yatırım", "enflasyon", "altın", "dolar", "borsa", "shorts"],
    "money": ["finance", "money", "investing", "economy", "gold", "stocks", "personal finance", "shorts"],
}


def youtube_bilgisi_yaz(kanal_kodu, metin, video_yolu):
    """Videonun yanina YouTube basligi, aciklamasi ve etiketlerini yazar."""
    etiketler = list(dict.fromkeys(metin.get("etiketler", []) + VARSAYILAN_ETIKETLER[kanal_kodu]))
    hashtagler = " ".join("#" + e.replace(" ", "") for e in etiketler[:5])
    ozet = metin.get("aciklama") or metin["sahneler"][0]["konusma"]
    baslik = metin["baslik"]
    if "#shorts" not in baslik.lower():
        baslik += " #shorts"
    bilgi = {
        "baslik": baslik[:100],
        "aciklama": ACIKLAMA_SABLONU[kanal_kodu].format(ozet=ozet, hashtagler=hashtagler),
        "etiketler": etiketler,
        "kanal": kanal_kodu,
        "dil": "tr" if kanal_kodu == "finans" else "en",
    }
    with open(os.path.splitext(video_yolu)[0] + ".json", "w", encoding="utf-8") as f:
        json.dump(bilgi, f, ensure_ascii=False, indent=2)
    with open(os.path.splitext(video_yolu)[0] + "_youtube.txt", "w", encoding="utf-8") as f:
        f.write(f"BASLIK:\n{bilgi['baslik']}\n\nACIKLAMA:\n{bilgi['aciklama']}\n\n"
                f"ETIKETLER:\n{', '.join(etiketler)}\n")


def kalite_kontrolu(video_yolu, ses_yolu, haric=()):
    """Videoyu otomatik kontrol eder; bulunan sorunlarin listesini dondurur."""
    sorunlar = []
    sure = ses_suresi(video_yolu)
    konusma = ses_suresi(ses_yolu)
    if sure < konusma:
        sorunlar.append(f"video ({sure:.1f}s) konusmadan ({konusma:.1f}s) kisa")
    if not 12 <= sure <= 120:   # hikaye videolari (Trendyol, YouTuber gibi) 60-100 sn olabilir; Shorts siniri 3 dk
        sorunlar.append(f"sure uygun degil: {sure:.1f}s")
    anlar = [0.1] + [x * 1.0 for x in range(1, int(sure))]
    parlaklik = kare_parlakliklari(video_yolu, anlar)
    # Ilk kare artik ayri hazirlanan kapakla degistiriliyor; burada kontrol edilmez
    karanlik_seri = 0
    for t, p in zip(anlar, parlaklik):
        if any(a <= t <= b for a, b in haric):
            karanlik_seri = 0
            continue  # grafik sahneleri bilerek koyu zeminli
        karanlik_seri = karanlik_seri + 1 if (p is not None and p < 30) else 0
        if karanlik_seri >= 3:
            sorunlar.append(f"{t - 2:.0f}. saniyede 3 sn'den uzun karanlik ekran")
            break
    try:
        with open(os.path.join(GECICI_KLASOR, "kalite_raporu.json"), "w", encoding="utf-8") as f:
            json.dump({"video": os.path.basename(video_yolu), "sure": sure, "parlaklik": parlaklik,
                       "sorunlar": sorunlar}, f, ensure_ascii=False, indent=1)
    except Exception:
        pass
    return sorunlar


def grafik_testi():
    os.makedirs(GECICI_KLASOR, exist_ok=True)
    for kod in GRAFIKLER:
        f = fiyatlari_getir(kod)
        mesaj(f"{kod}: {'OK ' + str(len(f)) + ' gun, son ' + str(round(f[-1], 4)) if f else 'ALINAMADI'}")
        _gunluk_kayit(f"TEST {kod}: {'OK' if f else 'YOK'}")


def ses_testi():
    """test_gorevi.json varsa: ayni metni farkli model/hiz ayarlariyla seslendirir."""
    yol = os.path.join(KLASOR, "test_gorevi.json")
    with open(yol, encoding="utf-8") as f:
        gorev = json.load(f)
    os.remove(yol)
    cikis = os.path.join(KLASOR, "ses_denemeleri")
    os.makedirs(cikis, exist_ok=True)
    for d in gorev["denemeler"]:
        govde = {"text": d.get("metin") or gorev["metin"], "model_id": d["model"]}
        if d.get("ayarlar"):
            govde["voice_settings"] = d["ayarlar"]
        try:
            zamanli = bool(d.get("zamanli"))      # altyazi zamanlamasi (with-timestamps) bu modelde calisiyor mu?
            yanit = requests.post(
                f"https://api.elevenlabs.io/v1/text-to-speech/{d['ses_id']}" + ("/with-timestamps" if zamanli else ""),
                params={"output_format": "mp3_44100_128"},
                headers={"xi-api-key": anahtar_oku(), "Content-Type": "application/json"},
                json=govde, timeout=120,
            )
            if yanit.status_code == 200:
                with open(os.path.join(cikis, d["ad"] + ".mp3"), "wb") as f:
                    if zamanli:
                        v = yanit.json()
                        f.write(base64.b64decode(v["audio_base64"]))
                        hz = v.get("alignment") or v.get("normalized_alignment")
                        mesaj(f"   zaman bilgisi: {'VAR' if hz and hz.get('characters') else 'YOK'} ({d['ad']}); etiket harfleri zamanda: {'EVET' if hz and '[' in ''.join(hz.get('characters', [])) else 'HAYIR'}")
                    else:
                        f.write(yanit.content)
                mesaj(f"Hazir: {d['ad']}")
                if d.get("izole"):   # ElevenLabs ses temizleme (gurultu + yanki)
                    try:
                        with open(os.path.join(cikis, d["ad"] + ".mp3"), "rb") as g:
                            iz = requests.post("https://api.elevenlabs.io/v1/audio-isolation",
                                               headers={"xi-api-key": anahtar_oku()}, files={"audio": (d["ad"] + ".mp3", g, "audio/mpeg")}, timeout=300)
                        if iz.status_code == 200:
                            with open(os.path.join(cikis, d["ad"] + "_izole.mp3"), "wb") as g:
                                g.write(iz.content)
                            mesaj(f"Hazir: {d['ad']}_izole")
                        else:
                            mesaj(f"HATA izole {d['ad']}: {iz.status_code} {iz.text[:300]}")
                    except Exception as e:
                        mesaj(f"HATA izole {d['ad']}: {e}")
            else:
                mesaj(f"HATA {d['ad']}: {yanit.status_code} {yanit.text[:300]}")
        except Exception as e:
            mesaj(f"HATA {d['ad']}: {e}")


# Abone ol cagrisi: bir gun VAR, bir gun YOK (Mustafa karari 2026-10-23; ilk cagrili gun cumartesi 2026-10-24).
# Cagri sahnesi metinde "takip" alaninda varsa o kullanilir, yoksa kanalin varsayilani.
TAKIP_ILK_GUN = dt.date(2026, 10, 24)
VARSAYILAN_TAKIP = {
    "finans": {"ekran": "MGO Finans'a *abone ol*", "konusma": "Daha fazlası için MGO Finans'a abone ol.",
               "gorsel": ["city skyscrapers", "stock chart"]},
    "money": {"ekran": "Follow *MGO Money*", "konusma": "For more, follow MGO Money.",
              "gorsel": ["skyscrapers city", "stock chart"]},
}


def takip_cagrisi_var(bugun=None):
    zorla = os.environ.get("TAKIP", "").strip()
    if zorla in ("0", "1"):
        return zorla == "1"
    bugun = bugun or dt.datetime.now(dt.timezone(dt.timedelta(hours=3))).date()
    return (bugun - TAKIP_ILK_GUN).days % 2 == 0


def takip_ekle(kanal_kodu, metin, bugun=None):
    """Cagrili gunlerde videonun sonuna abone ol sahnesi ekler (metinler.json'a dokunmaz)."""
    if not takip_cagrisi_var(bugun):
        return metin
    sahne = metin.get("takip") or VARSAYILAN_TAKIP.get(kanal_kodu)
    if not sahne:
        return metin
    yeni = dict(metin)
    yeni["sahneler"] = list(metin["sahneler"]) + [sahne]
    return yeni


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "grafik":
        if os.path.exists(os.path.join(KLASOR, "youtube_gorevi.json")):
            sys.path.insert(0, KLASOR)
            import youtube_yukle
            youtube_yukle.gorevi_calistir()
        elif os.path.exists(os.path.join(KLASOR, "indir_gorevi.json")):
            kutuphane_indir()
        elif os.path.exists(os.path.join(KLASOR, "test_gorevi.json")):
            ses_testi()
        else:
            grafik_testi()
        return
    if len(sys.argv) < 2 or sys.argv[1] not in KANALLAR:
        mesaj("Kullanim: python robot.py money   veya   python robot.py finans")
        sys.exit(1)
    kanal_kodu = sys.argv[1]
    os.makedirs(VIDEO_KLASORU, exist_ok=True)
    os.makedirs(GECICI_KLASOR, exist_ok=True)

    metinler = metinleri_oku()
    sira = next((i for i, m in enumerate(metinler) if m["kanal"] == kanal_kodu and not m.get("yapildi")), None)
    if sira is None:
        mesaj(f"{kanal_kodu} icin hazir metin kalmadi. Claude'dan yeni metin iste.")
        sys.exit(0)
    v2 = metinler[sira].get("format") == "v2"      # yeni bicim: abone cagrisi animasyonla, konusmada abone ol yok
    metin = metinler[sira] if v2 else takip_ekle(kanal_kodu, metinler[sira])
    mesaj("Abone ol cagrisi: " + ("VAR" if len(metin["sahneler"]) > len(metinler[sira]["sahneler"]) else "YOK") + (" (v2 bicimi)" if v2 else ""))
    baslangic = time.time()

    mesaj(f"Video hazirlaniyor: {metin['baslik']}")
    tam_metin = " ".join(s["konusma"] for s in metin["sahneler"])
    ses_yolu = os.path.join(GECICI_KLASOR, "ses.mp3")
    mesaj("1/2 Ses olusturuluyor (ElevenLabs)...")
    hiza = sesi_olustur(tam_metin, KANALLAR[kanal_kodu], ses_yolu)
    hiza = sesi_sikilastir(ses_yolu, hiza)
    ses_isle(ses_yolu, KANALLAR[kanal_kodu])

    video_adi = f"{kanal_kodu}_{metin['id']}.mp4"
    video_yolu = os.path.join(VIDEO_KLASORU, video_adi)
    mesaj("2/2 Video hazirlaniyor (grafikler + altyazi)...")
    if v2:
        import yeni_video
        yeni_video.video_yap(sys.modules[__name__], kanal_kodu, metin, ses_yolu, hiza, video_yolu)
        video_yap.grafik_araliklari = list(getattr(yeni_video.video_yap, "grafik_araliklari", []))
    else:
        video_yap(kanal_kodu, metin, ses_yolu, hiza, video_yolu)

    youtube_bilgisi_yaz(kanal_kodu, metin, video_yolu)
    if v2:
        yeni_video.aciklamaya_ekle(video_yolu, getattr(yeni_video.video_yap, "lisanslar", []))
    sorunlar = kalite_kontrolu(video_yolu, ses_yolu, getattr(video_yap, "grafik_araliklari", ()))
    if sorunlar:
        mesaj("KALITE UYARISI: " + " | ".join(sorunlar))
    else:
        mesaj("Kalite kontrolu: sorun bulunmadi")

    metinler[sira]["yapildi"] = True
    metinleri_kaydet(metinler)
    mesaj(f"BITTI! ({int(time.time() - baslangic)} saniye) Video: videolar\\{video_adi}")
    mesaj(f"YouTube basligi: {metin['baslik']}")


if __name__ == "__main__":
    main()
