"""Sert piyasa sokunu yakalar (GitHub'da calisir, Claude kotasi KULLANMAZ).

Sadece FIYAT: Bitcoin, altin, dolar/TL, BIST100, S&P500, Nasdaq. Haber ve sirket haberi bakilmaz.
Her gun 14:00 TR calisir, olay.json yazar. Sert hareket varsa alarm=true; 14:30 Claude kontrolu o gunun videosunu soka gore yazar."""
import datetime as dt
import json
import os
import re
from urllib.parse import quote

import requests

KLASOR = os.path.dirname(os.path.abspath(__file__))
TR = dt.timezone(dt.timedelta(hours=3))
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}

# Gunluk degisim (%) bundan buyukse alarm. kanallar: hangi kanal icin onemli
FIYATLAR = {
    "BTC": {"kaynak": [("coinbase", "BTC-USD"), ("kraken", "XBTUSD"), ("coingecko", "bitcoin"), ("yahoo", "BTC-USD")],
            "esik": 6.0, "kanallar": ("finans", "money")},
    "ALTIN": {"kaynak": [("coinbase", "PAXG-USD"), ("kraken", "PAXGUSD"), ("yahoo", "GC=F")],
              "esik": 3.0, "kanallar": ("finans", "money")},
    "DOLAR/TL": {"kaynak": [("frankfurter", "USD-TRY"), ("yahoo", "TRY=X")], "esik": 3.0, "kanallar": ("finans",)},
    "BIST100": {"kaynak": [("google", "XU100:INDEXIST"), ("cnbc", ".XU100"), ("yahoo", "^XU100")],
                "esik": 5.0, "kanallar": ("finans",)},
    "S&P500": {"kaynak": [("cnbc", ".SPX"), ("google", ".INX:INDEXSP"), ("yahoo", "^GSPC")], "esik": 3.0, "kanallar": ("money", "finans")},
    "NASDAQ": {"kaynak": [("cnbc", ".IXIC"), ("google", ".IXIC:INDEXNASDAQ"), ("yahoo", "^IXIC")], "esik": 3.0, "kanallar": ("money", "finans")},
}


def mesaj(y):
    print(">> " + y, flush=True)


def get(url, **kw):
    return requests.get(url, headers=UA, timeout=25, **kw)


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


def main():
    hatalar = []
    simdi = dt.datetime.now(TR)
    fiyatlar = fiyat_bak(hatalar)
    cikti = {"tarih": simdi.date().isoformat(), "saat": simdi.strftime("%H:%M"), "alarm": {}, "neden": {},
             "fiyatlar": fiyatlar, "hata": hatalar}
    for kanal in ("finans",):  # Money durduruldu 2026-10-29
        nedenler = [f"{ad} {f['degisim_yuzde']:+.1f}% (esik {f['esik']}%)"
                    for ad, f in fiyatlar.items() if f["alarm"] and kanal in f["kanallar"]]
        cikti["alarm"][kanal] = bool(nedenler)
        cikti["neden"][kanal] = nedenler
    with open(os.path.join(KLASOR, "olay.json"), "w", encoding="utf-8") as f:
        json.dump(cikti, f, ensure_ascii=False, indent=1)
    mesaj(f"sok taramasi bitti: alarm={cikti['alarm']} hata={len(hatalar)}")
    for ad, f in fiyatlar.items():
        mesaj(f"  {ad}: {f['degisim_yuzde']:+.2f}% ({f['kaynak']})")
    for hh in hatalar:
        mesaj("  uyari: " + hh)
    # Mustafa karari (2026-11-06): sert piyasa haberi yapmiyoruz, Telegram'a "bugunun videosu buna gore yapilacak" mesaji gonderilmez.
    if False and any(cikti["alarm"].values()):
        try:
            import telegram
            satirlar = ["⚡ Sert piyasa hareketi var, bugünün videosu buna göre yapılacak:"]
            for k, n in cikti["neden"].items():
                if n:
                    satirlar.append(("MGO Finans: " if k == "finans" else "MGO Money: ") + "; ".join(n[:2]))
            telegram.gonder("\n".join(satirlar))
        except Exception as e:
            mesaj(f"Telegram: {e}")


if __name__ == "__main__":
    main()
