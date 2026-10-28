# Gunluk bakim (GitHub'da calisir, Claude kotasi kullanmaz):
#  YouTube istatistiklerini toplar -> istatistik.json
import base64
import datetime as dt
import hashlib
import json
import os
import sys

import requests

KLASOR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KLASOR)
def mesaj(y):
    print(">> " + y, flush=True)


def _sure(iso):
    """PT31S / PT1M2S -> saniye"""
    import re
    m = re.match(r"PT(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    return (int(m.group(1) or 0) * 60 + int(m.group(2) or 0)) if m else None


def _yt_analiz(kanal, videolar):
    """YouTube Analytics: ortalama izlenme yuzdesi/suresi (sadece yeni izin verildiyse calisir)."""
    import youtube_yukle as yy
    try:
        from googleapiclient.discovery import build
        k = yy.kimlik(kanal)
        if "https://www.googleapis.com/auth/yt-analytics.readonly" not in (k.scopes or []):
            return
        an = build("youtubeAnalytics", "v2", credentials=k, cache_discovery=False)
        r = an.reports().query(ids="channel==MINE", startDate="2026-10-01", endDate=dt.date.today().isoformat(),
                               metrics="views,averageViewDuration,averageViewPercentage,subscribersGained",
                               dimensions="video", sort="-views", maxResults=200).execute()
        tablo = {row[0]: row[1:] for row in r.get("rows", [])}
        for v in videolar:
            if v.get("platform") == "youtube" and v.get("kanal") == kanal and v["id"] in tablo:
                _, sure, yuzde, abone = tablo[v["id"]]
                v.update({"ort_izleme_sn": sure, "izlenme_yuzde": round(yuzde, 1), "kazandirilan_abone": abone})
    except Exception as e:
        mesaj(f"YouTube analiz alinamadi ({kanal}): {str(e)[:150]}")


def istatistik():
    import youtube_yukle as yy
    with open(os.path.join(KLASOR, "yuklenenler.json"), encoding="utf-8") as f:
        liste = json.load(f)
    sonuc = {"tarih": dt.date.today().isoformat(), "videolar": []}
    for kanal in ("finans",):  # Money durduruldu 2026-10-29
        ids = [x["youtube_id"] for x in liste if x.get("kanal") == kanal and x.get("youtube_id")]
        if ids:
            try:
                yt = yy.servis(kanal)
                for i in range(0, len(ids), 50):
                    r = yt.videos().list(part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50])).execute()
                    for v in r.get("items", []):
                        s = v["statistics"]
                        sonuc["videolar"].append({"platform": "youtube", "kanal": kanal, "id": v["id"],
                            "baslik": v["snippet"]["title"], "yayin": v["snippet"]["publishedAt"][:10],
                            "izlenme": int(s.get("viewCount", 0)), "begeni": int(s.get("likeCount", 0)),
                            "yorum": int(s.get("commentCount", 0)),
                            "saniye": _sure(v.get("contentDetails", {}).get("duration", "")),
                            "yayin_saat": v["snippet"]["publishedAt"]})
                _yt_analiz(kanal, sonuc["videolar"])
                kn = yt.channels().list(part="statistics", mine=True).execute()["items"][0]["statistics"]
                sonuc[f"{kanal}_abone"] = int(kn.get("subscriberCount", 0))
            except Exception as e:
                mesaj(f"YouTube istatistik hatasi ({kanal}): {e}")
    with open(os.path.join(KLASOR, "istatistik.json"), "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=2)
    # Gecmis: her olcum saklanir, boylece "ilk 24 saatte kac izlenme" gibi karsilastirmalar yapilabilir
    gyol = os.path.join(KLASOR, "istatistik_gecmis.json")
    try:
        with open(gyol, encoding="utf-8") as f:
            gecmis = json.load(f)
    except Exception:
        gecmis = []
    gecmis.append({"zaman": dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"),
                   "abone": {k: v for k, v in sonuc.items() if k.endswith(("_abone", "_takipci"))},
                   "v": {x["id"]: {k: x.get(k) for k in ("izlenme", "begeni", "yorum", "goruntulenme", "erisim",
                                                         "ort_izleme_ms", "paylasim", "kaydetme",
                                                         "izlenme_yuzde", "ort_izleme_sn", "kazandirilan_abone") if x.get(k) is not None}
                         for x in sonuc["videolar"]}})
    with open(gyol, "w", encoding="utf-8") as f:
        json.dump(gecmis[-120:], f, ensure_ascii=False)
    mesaj(f"Istatistik toplandi: {len(sonuc['videolar'])} kayit")


if __name__ == "__main__":
    istatistik()
