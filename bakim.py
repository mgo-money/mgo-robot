# Gunluk bakim (GitHub'da calisir, Claude kotasi kullanmaz):
#  1) Instagram anahtarlarini 30 gunde bir yeniler (sifreli olarak depoda saklar)
#  2) YouTube + Instagram istatistiklerini toplar -> istatistik.json
import base64
import datetime as dt
import hashlib
import json
import os
import sys

import requests

KLASOR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KLASOR)
IG_API = "https://graph.instagram.com/v21.0"


def mesaj(y):
    print(">> " + y, flush=True)


def _fernet():
    from cryptography.fernet import Fernet
    with open(os.path.join(KLASOR, "anahtar.txt"), encoding="utf-8") as f:
        tohum = f.read().strip() + "|mgo-ig"
    return Fernet(base64.urlsafe_b64encode(hashlib.sha256(tohum.encode()).digest()))


def ig_yukle_ve_yenile():
    f = _fernet()
    for kanal in ("money", "finans"):
        enc = os.path.join(KLASOR, f"ig_{kanal}.enc")
        js = os.path.join(KLASOR, f"instagram_{kanal}.json")
        if os.path.exists(enc):
            with open(enc, "rb") as d:
                bilgi = json.loads(f.decrypt(d.read()))
        else:
            with open(js, encoding="utf-8") as d:
                bilgi = json.load(d)
        kayit = dt.date.fromisoformat(bilgi.get("kayit", "2026-10-14"))
        if (dt.date.today() - kayit).days >= 30:
            r = requests.get(f"{IG_API.rsplit('/', 1)[0]}/refresh_access_token",
                             params={"grant_type": "ig_refresh_token", "access_token": bilgi["token"]},
                             timeout=30).json()
            if "access_token" in r:
                bilgi["token"] = r["access_token"]
                bilgi["kayit"] = dt.date.today().isoformat()
                with open(enc, "wb") as d:
                    d.write(f.encrypt(json.dumps(bilgi).encode()))
                mesaj(f"Instagram anahtari yenilendi ({kanal})")
            else:
                mesaj(f"UYARI: Instagram yenileme olmadi ({kanal}): {r.get('error', r)}")
        with open(js, "w", encoding="utf-8") as d:
            json.dump(bilgi, d)


def _sure(iso):
    """PT31S / PT1M2S -> saniye"""
    import re
    m = re.match(r"PT(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    return (int(m.group(1) or 0) * 60 + int(m.group(2) or 0)) if m else None


def _ig_insights(medya_id, token):
    """Reels icin izlenme, erisim, ortalama izlenme suresi (izin varsa)."""
    ad = {"views": "goruntulenme", "reach": "erisim", "ig_reels_avg_watch_time": "ort_izleme_ms",
          "shares": "paylasim", "saved": "kaydetme"}
    sonuc = {}
    for metrik in ad:
        try:
            r = requests.get(f"{IG_API}/{medya_id}/insights", params={"metric": metrik, "access_token": token},
                             timeout=30).json()
            d = r.get("data")
            if d:
                sonuc[ad[metrik]] = d[0]["values"][0]["value"]
        except Exception:
            pass
    return sonuc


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
    for kanal in ("money", "finans"):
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
        try:
            with open(os.path.join(KLASOR, f"instagram_{kanal}.json"), encoding="utf-8") as f:
                ig = json.load(f)
            r = requests.get(f"{IG_API}/{ig['user_id']}/media", params={"access_token": ig["token"],
                "fields": "caption,timestamp,like_count,comments_count,permalink", "limit": 50}, timeout=30).json()
            for m in r.get("data", []):
                ek = _ig_insights(m["id"], ig["token"])
                sonuc["videolar"].append({"platform": "instagram", "kanal": kanal, "id": m["id"],
                    "baslik": (m.get("caption") or "").split("\n")[0][:80], "yayin": m["timestamp"][:10],
                    "begeni": m.get("like_count", 0), "yorum": m.get("comments_count", 0),
                    "link": m.get("permalink"), **ek})
            p = requests.get(f"{IG_API}/me", params={"access_token": ig["token"],
                "fields": "followers_count"}, timeout=30).json()
            sonuc[f"ig_{kanal}_takipci"] = p.get("followers_count")
        except Exception as e:
            mesaj(f"Instagram istatistik hatasi ({kanal}): {e}")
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
    try:
        ig_yukle_ve_yenile()
    except Exception as e:
        mesaj(f"Instagram anahtar bakimi hatasi: {e}")
    istatistik()
