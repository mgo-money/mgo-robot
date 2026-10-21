"""Buyuk olay taramasi (GitHub'da calisir, Claude kotasi KULLANMAZ).

Her gun 14:00 TR: fiyat hareketi + haber basliklari + Google Trends bakilir, olay.json yazilir.
Alarm varsa ("finans" ya da "money" true) 14:30'daki Claude video kontrolu o gunun videosunu olay uzerine yeniden yazar.
Esikler asagida; olay.json icindeki ham sayilar esikleri ayarlamak icin kaydedilir."""
import datetime as dt
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from urllib.parse import quote

import requests

KLASOR = os.path.dirname(os.path.abspath(__file__))
TR = dt.timezone(dt.timedelta(hours=3))
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}

# ---------------------------------------------------------------- ESIKLER
# Son kapanisa gore gunluk degisim (%) bundan buyukse alarm. kanallar: hangi kanal icin onemli
FIYATLAR = {
    "BTC": {"yahoo": "BTC-USD", "esik": 5.0, "kanallar": ("finans", "money")},
    "ALTIN": {"yahoo": "GC=F", "esik": 2.0, "kanallar": ("finans", "money")},
    "DOLAR/TL": {"yahoo": "TRY=X", "esik": 2.0, "kanallar": ("finans",)},
    "BIST100": {"yahoo": "XU100.IS", "esik": 3.0, "kanallar": ("finans",)},
    "S&P500": {"yahoo": "^GSPC", "esik": 2.0, "kanallar": ("money", "finans")},
    "NASDAQ": {"yahoo": "^IXIC", "esik": 2.5, "kanallar": ("money", "finans")},
}
# Ayni hikaye en az kac farkli kaynakta basliksa "aday" olur; sonra Google Haberler'de kac yayin kapsadigina bakilir
ADAY_KAYNAK = 3
YAYIN_ESIK = {"finans": 12, "money": 20}
TRENDS_ESIK = 100000  # Google Trends'te finans kelimesi icin tahmini arama sayisi

HABER_KAYNAKLARI = {
    "finans": [
        ("GoogleHaber", "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=tr&gl=TR&ceid=TR:tr"),
        ("BloombergHT", "https://www.bloomberght.com/rss"),
        ("AA Ekonomi", "https://www.aa.com.tr/tr/rss/default?cat=ekonomi"),
        ("Dunya", "https://www.dunya.com/rss?dunya"),
        ("NTV Ekonomi", "https://www.ntv.com.tr/ekonomi.rss"),
    ],
    "money": [
        ("GoogleNews", "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=en-US&gl=US&ceid=US:en"),
        ("CNBC", "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10000664"),
        ("MarketWatch", "https://feeds.content.dowjones.io/public/rss/mw_topstories"),
        ("YahooFinance", "https://finance.yahoo.com/news/rssindex"),
        ("BBCBusiness", "https://feeds.bbci.co.uk/news/business/rss.xml"),
    ],
}
TRENDS = {"finans": "TR", "money": "US"}
TRENDS_KELIME = {
    "finans": ("dolar", "altın", "altin", "bitcoin", "borsa", "bist", "faiz", "enflasyon", "asgari ücret", "zam",
               "merkez bankası", "fed", "kripto", "euro", "akaryakıt", "benzin", "kredi", "ekonomi", "tcmb", "tl"),
    "money": ("bitcoin", "stock", "stocks", "gold", "fed", "inflation", "recession", "crash", "dow", "nasdaq",
              "s&p", "tariff", "tariffs", "interest rate", "rate cut", "rate hike", "crypto", "ethereum",
              "oil", "market", "layoffs"),
}

DURAK = set("""the and for with that this from have has had are was were will would about after over into more than
their they them what when where which while your you our out not but its his her she him how why who new says said
year years week today amid also been being just could should may might can one two three
için ile veya daha çok gibi olarak sonra önce kadar bir ama fakat bunu şunu bunun şunun oldu olan olacak etti ediyor
yeni son dün bugün yarın haftalık günlük açıkladı açıklandı""".split())
KISA_ONEMLI = {"fed", "btc", "abd", "bist", "eth", "oil", "cpi", "imf", "ecb", "usd", "eur", "gdp", "tl", "ppi", "opec"}


def mesaj(y):
    print(">> " + y, flush=True)


def get(url, **kw):
    return requests.get(url, headers=UA, timeout=25, **kw)


# ---------------------------------------------------------------- fiyatlar
def fiyat_bak(hatalar):
    sonuc = {}
    for ad, b in FIYATLAR.items():
        try:
            r = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(b['yahoo'])}",
                    params={"range": "10d", "interval": "1d"})
            kapanis = [x for x in r.json()["chart"]["result"][0]["indicators"]["quote"][0]["close"] if x]
            son, onceki = kapanis[-1], kapanis[-2]
            ust = abs((son / onceki - 1) * 100) >= b["esik"]
            sonuc[ad] = {"son": round(son, 2), "degisim_yuzde": round((son / onceki - 1) * 100, 2),
                         "esik": b["esik"], "alarm": ust, "kanallar": list(b["kanallar"])}
        except Exception as e:
            hatalar.append(f"fiyat {ad}: {str(e)[:100]}")
    return sonuc


# ---------------------------------------------------------------- haberler
def jeton(baslik):
    t = set()
    for w in re.findall(r"[\w$%&.]+", baslik.lower()):
        w = w.strip(".")
        if w in DURAK:
            continue
        if len(w) >= 4 or w in KISA_ONEMLI or any(c.isdigit() for c in w):
            t.add(w)
    return t


def rss_oku(ad, url):
    kok = ET.fromstring(get(url).content)
    liste = []
    for it in kok.iter("item"):
        baslik = (it.findtext("title") or "").strip()
        kaynak = ad
        s = it.find("source")
        if s is not None and (s.text or "").strip():
            kaynak = s.text.strip()
            baslik = re.sub(r"\s+-\s+" + re.escape(kaynak) + r"\s*$", "", baslik)
        if baslik:
            liste.append({"kaynak": kaynak, "baslik": baslik, "jeton": jeton(baslik)})
    return liste


def kumele(basliklar):
    """Ayni olayi anlatan basliklari bir araya getirir (en az 3 ortak onemli kelime)."""
    kumeler = []
    for b in basliklar:
        for k in kumeler:
            ortak = b["jeton"] & k["cekirdek"]
            if len(ortak) >= 3 and len(ortak) / len(b["jeton"] | k["cekirdek"]) >= 0.2:
                k["ogeler"].append(b)
                k["cekirdek"] |= b["jeton"] if len(k["ogeler"]) <= 3 else set()
                break
        else:
            kumeler.append({"cekirdek": set(b["jeton"]), "ogeler": [b]})
    return kumeler


def yayin_say(kelimeler, dil):
    """Google Haberler'de son 24 saatte bu konuyu kac farkli yayin yazmis."""
    q = quote(" ".join(kelimeler) + " when:1d")
    ek = "hl=tr&gl=TR&ceid=TR:tr" if dil == "finans" else "hl=en-US&gl=US&ceid=US:en"
    kok = ET.fromstring(get(f"https://news.google.com/rss/search?q={q}&{ek}").content)
    return len({(it.findtext("source") or "").strip() for it in kok.iter("item") if (it.findtext("source") or "").strip()})


def haber_bak(kanal, hatalar):
    hepsi, kaynaklar_ok = [], []
    for ad, url in HABER_KAYNAKLARI[kanal]:
        try:
            ogeler = rss_oku(ad, url)
            hepsi += ogeler
            kaynaklar_ok.append(f"{ad}:{len(ogeler)}")
        except Exception as e:
            hatalar.append(f"haber {ad}: {str(e)[:100]}")
    adaylar = []
    for k in kumele(hepsi):
        kaynaklar = {o["kaynak"] for o in k["ogeler"]}
        if len(kaynaklar) >= ADAY_KAYNAK:
            sayim = {}
            for o in k["ogeler"]:
                for j in o["jeton"]:
                    sayim[j] = sayim.get(j, 0) + 1
            anahtar = [j for j, _ in sorted(sayim.items(), key=lambda x: (-x[1], x[0]))[:4]]
            adaylar.append({"baslik": k["ogeler"][0]["baslik"], "kaynak_sayisi": len(kaynaklar),
                            "kaynaklar": sorted(kaynaklar)[:8], "anahtar": anahtar})
    adaylar.sort(key=lambda a: -a["kaynak_sayisi"])
    adaylar = adaylar[:3]
    for a in adaylar:
        try:
            a["yayin_sayisi_24s"] = yayin_say(a["anahtar"], kanal)
        except Exception as e:
            hatalar.append(f"yayin sayimi: {str(e)[:100]}")
            a["yayin_sayisi_24s"] = 0
        a["alarm"] = a["yayin_sayisi_24s"] >= YAYIN_ESIK[kanal]
    return {"kaynaklar": kaynaklar_ok, "toplam_baslik": len(hepsi), "adaylar": adaylar}


# ---------------------------------------------------------------- Google Trends
def trafik_say(s):
    m = re.search(r"([\d.,]+)\s*([KkMm]?)", s or "")
    if not m:
        return 0
    n = float(m.group(1).replace(",", ""))
    return int(n * {"": 1, "k": 1000, "m": 1000000}[m.group(2).lower()])


def trends_bak(kanal, hatalar):
    geo = TRENDS[kanal]
    sonuc = {"geo": geo, "konular": [], "finans": []}
    for url in (f"https://trends.google.com/trending/rss?geo={geo}",
                f"https://trends.google.com/trends/trendingsearches/daily/rss?geo={geo}"):
        try:
            kok = ET.fromstring(get(url).content)
            for it in kok.iter("item"):
                baslik = (it.findtext("title") or "").strip()
                trafik = ""
                for ch in it:
                    if ch.tag.endswith("approx_traffic"):
                        trafik = ch.text or ""
                sonuc["konular"].append({"konu": baslik, "trafik": trafik})
                dusuk = baslik.lower()
                if any(re.search(r"(?<!\w)" + re.escape(k) + r"(?!\w)", dusuk) for k in TRENDS_KELIME[kanal]):
                    sonuc["finans"].append({"konu": baslik, "trafik": trafik, "sayi": trafik_say(trafik),
                                            "alarm": trafik_say(trafik) >= TRENDS_ESIK})
            if sonuc["konular"]:
                break
        except Exception as e:
            hatalar.append(f"trends {geo}: {str(e)[:100]}")
    sonuc["konular"] = sonuc["konular"][:15]
    return sonuc


# ---------------------------------------------------------------- ana akis
def main():
    hatalar = []
    simdi = dt.datetime.now(TR)
    fiyatlar = fiyat_bak(hatalar)
    cikti = {"tarih": simdi.date().isoformat(), "saat": simdi.strftime("%H:%M"), "alarm": {}, "neden": {},
             "fiyatlar": fiyatlar, "haberler": {}, "trends": {}, "hata": hatalar}
    for kanal in ("finans", "money"):
        nedenler = []
        for ad, f in fiyatlar.items():
            if f["alarm"] and kanal in f["kanallar"]:
                nedenler.append(f"{ad} {f['degisim_yuzde']:+.1f}% (esik {f['esik']}%)")
        h = haber_bak(kanal, hatalar)
        cikti["haberler"][kanal] = h
        for a in h["adaylar"]:
            if a["alarm"]:
                nedenler.append(f"Haber: {a['baslik'][:90]} ({a['kaynak_sayisi']} kaynak, {a['yayin_sayisi_24s']} yayin)")
        t = trends_bak(kanal, hatalar)
        cikti["trends"][kanal] = t
        for x in t["finans"]:
            if x["alarm"]:
                nedenler.append(f"Google Trends {t['geo']}: {x['konu']} ({x['trafik']})")
        cikti["alarm"][kanal] = bool(nedenler)
        cikti["neden"][kanal] = nedenler
    with open(os.path.join(KLASOR, "olay.json"), "w", encoding="utf-8") as f:
        json.dump(cikti, f, ensure_ascii=False, indent=1)
    mesaj(f"olay taramasi bitti: alarm={cikti['alarm']} hata={len(hatalar)}")
    for k, n in cikti["neden"].items():
        for x in n:
            mesaj(f"  [{k}] {x}")
    for hh in hatalar:
        mesaj("  uyari: " + hh)
    if any(cikti["alarm"].values()):
        try:
            import telegram
            satirlar = ["⚡ Büyük olay bulundu, bugünün videosu bu olaya göre yapılacak:"]
            for k, n in cikti["neden"].items():
                if n:
                    satirlar.append(("MGO Finans: " if k == "finans" else "MGO Money: ") + "; ".join(n[:2]))
            telegram.gonder("\n".join(satirlar))
        except Exception as e:
            mesaj(f"Telegram: {e}")


if __name__ == "__main__":
    main()
