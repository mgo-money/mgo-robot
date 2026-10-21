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
    "BTC": {"kaynak": [("coinbase", "BTC-USD"), ("kraken", "XBTUSD"), ("coingecko", "bitcoin"), ("yahoo", "BTC-USD")],
            "esik": 5.0, "kanallar": ("finans", "money")},
    "ALTIN": {"kaynak": [("coinbase", "PAXG-USD"), ("kraken", "PAXGUSD"), ("yahoo", "GC=F")],
              "esik": 2.0, "kanallar": ("finans", "money")},
    "DOLAR/TL": {"kaynak": [("frankfurter", "USD-TRY"), ("yahoo", "TRY=X")], "esik": 2.0, "kanallar": ("finans",)},
    "BIST100": {"kaynak": [("google", "XU100:INDEXIST"), ("cnbc", ".XU100"), ("yahoo", "^XU100")],
                "esik": 3.0, "kanallar": ("finans",)},
    "S&P500": {"kaynak": [("cnbc", ".SPX"), ("google", ".INX:INDEXSP"), ("yahoo", "^GSPC")], "esik": 2.0, "kanallar": ("money", "finans")},
    "NASDAQ": {"kaynak": [("cnbc", ".IXIC"), ("google", ".IXIC:INDEXNASDAQ"), ("yahoo", "^IXIC")], "esik": 2.5, "kanallar": ("money", "finans")},
}
# Ayni hikaye en az kac farkli kaynakta basliksa "aday" olur; sonra Google Haberler'de kac yayin kapsadigina bakilir
ADAY_KAYNAK = 3
YAYIN_ESIK = {"finans": 50, "money": 100}
TRENDS_ESIK = 100000  # Google Trends'te finans kelimesi icin tahmini arama sayisi

HABER_KAYNAKLARI = {
    "finans": [
        ("GoogleHaber", "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=tr&gl=TR&ceid=TR:tr"),
        ("BloombergHT", "https://www.bloomberght.com/rss"),
        ("AA Ekonomi", "https://www.aa.com.tr/tr/rss/default?cat=ekonomi"),
        ("Dunya", "https://www.dunya.com/rss?dunya"),
        ("CNN Turk", "https://www.cnnturk.com/feed/rss/ekonomi/news"),
        ("Sabah", "https://www.sabah.com.tr/rss/ekonomi.xml"),
    ],
    "money": [
        ("GoogleNews", "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=en-US&gl=US&ceid=US:en"),
        ("CNBC", "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10000664"),
        ("MarketWatch", "https://feeds.content.dowjones.io/public/rss/mw_topstories"),
        ("WSJ Markets", "https://feeds.a.dj.com/rss/RSSMarketsMain.xml"),
        ("CNBC Top", "https://www.cnbc.com/id/100003114/device/rss/rss.html"),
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


ILGILI = ("borsa", "hisse", "faiz", "enflasyon", "dolar", "altın", "bitcoin", "kripto", "spk", "tcmb", "merkez bankası",
          "bist", "fed", "petrol", "yatırım", "banka", "kredi", "zam", "vergi", "ekonomi", "piyasa", "şirket", "satın al",
          "birleş", "stock", "shares", "market", "rate", "inflation", "gold", "crypto", "oil", "tariff", "earnings",
          "merger", "merge", "bank", "tesla", "recession", "jobs", "dow", "nasdaq", "treasury", "dollar", "billion")


def mesaj(y):
    print(">> " + y, flush=True)


def get(url, **kw):
    return requests.get(url, headers=UA, timeout=25, **kw)


# ---------------------------------------------------------------- fiyatlar
def _yahoo(sembol):
    r = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(sembol)}", params={"range": "10d", "interval": "1d"})
    k = [x for x in r.json()["chart"]["result"][0]["indicators"]["quote"][0]["close"] if x]
    return k[-1], k[-2]


def _stooq(sembol):
    satirlar = get("https://stooq.com/q/d/l/", params={"s": sembol, "i": "d"}).text.strip().splitlines()
    k = [float(x.split(",")[4]) for x in satirlar[1:] if x.count(",") >= 4 and x.split(",")[4] not in ("", "null")]
    if len(k) < 2:
        raise ValueError("stooq veri yok")
    return k[-1], k[-2]


def _coinbase(urun):
    j = get(f"https://api.exchange.coinbase.com/products/{urun}/stats").json()
    return float(j["last"]), float(j["open"])  # son fiyat, 24 saat once acilis


def _kraken(cift):
    j = get("https://api.kraken.com/0/public/Ticker", params={"pair": cift}).json()
    v = list(j["result"].values())[0]
    return float(v["c"][0]), float(v["o"])


def _coingecko(kimlik):
    j = get("https://api.coingecko.com/api/v3/simple/price",
            params={"ids": kimlik, "vs_currencies": "usd", "include_24hr_change": "true"}).json()[kimlik]
    return j["usd"], j["usd"] / (1 + j["usd_24h_change"] / 100)


def _frankfurter(cift):
    baz, hedef = cift.split("-")
    bas = (dt.date.today() - dt.timedelta(days=10)).isoformat()
    oran = get(f"https://api.frankfurter.app/{bas}..", params={"from": baz, "to": hedef}).json()["rates"]
    k = [oran[g][hedef] for g in sorted(oran)]
    return k[-1], k[-2]


def _cnbc(sembol):
    j = get("https://quote.cnbc.com/quote-html-webservice/restQuote/symbolType/symbol",
            params={"symbols": sembol, "requestMethod": "itv", "noform": 1, "partnerId": 2, "fund": 1,
                    "exthrs": 1, "output": "json"}).json()
    q = j["FormattedQuoteResult"]["FormattedQuote"][0]
    son = float(str(q["last"]).replace(",", ""))
    try:  # son seansin degisimi (borsa kapaliyken last = onceki kapanis olur, bu yuzden % degisimi kullan)
        yuzde = float(str(q.get("change_pct", "")).replace("%", "").replace("+", "").replace(",", ""))
        return son, son / (1 + yuzde / 100)
    except ValueError:
        return son, float(str(q["previous_day_closing"]).replace(",", ""))


def _google(sembol):
    h = get(f"https://www.google.com/finance/quote/{sembol}", params={"hl": "en"}).text
    son = re.search(r'data-last-price="([\d.]+)"', h)
    onceki = re.search(r"Previous close.{0,400}?>\s*\$?([\d,]+\.?\d*)\s*<", h, re.S)
    if not (son and onceki):
        raise ValueError("google verisi okunamadi")
    return float(son.group(1)), float(onceki.group(1).replace(",", ""))


KAYNAK_FN = {"cnbc": _cnbc, "google": _google, "yahoo": _yahoo, "stooq": _stooq, "coinbase": _coinbase, "kraken": _kraken, "coingecko": _coingecko,
             "frankfurter": _frankfurter}


def fiyat_bak(hatalar):
    sonuc = {}
    for ad, b in FIYATLAR.items():
        denemeler = []
        for tur, sembol in b["kaynak"]:
            try:
                son, onceki = KAYNAK_FN[tur](sembol)
                degisim = (son / onceki - 1) * 100
                sonuc[ad] = {"son": round(son, 2), "degisim_yuzde": round(degisim, 2), "esik": b["esik"],
                             "alarm": abs(degisim) >= b["esik"], "kanallar": list(b["kanallar"]),
                             "kaynak": f"{tur}:{sembol}"}
                break
            except Exception as e:
                denemeler.append(f"{tur}:{sembol} {str(e)[:60]}")
        else:
            hatalar.append(f"fiyat {ad}: hicbir kaynak calismadi ({' | '.join(denemeler)})")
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
        metin = " ".join(o["baslik"] for o in k["ogeler"]).lower()
        if len(kaynaklar) >= ADAY_KAYNAK and any(x in metin for x in ILGILI):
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
