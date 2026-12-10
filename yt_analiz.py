"""Kanal teshisi: trafik kaynagi, ulke, gunluk izlenme, abone kazanc/kayip (yalniz okur)."""
import json, datetime as dt
import youtube_yukle as yy
from googleapiclient.discovery import build
k = yy.kimlik("finans")
an = build("youtubeAnalytics", "v2", credentials=k, cache_discovery=False)
bit = dt.date.today().isoformat(); bas = "2026-11-20"
def q(**kw):
    try:
        return an.reports().query(ids="channel==MINE", startDate=kw.pop("bas", bas), endDate=bit, **kw).execute()
    except Exception as e:
        return {"hata": str(e)[:200]}
def yaz(baslik, r):
    print("\n==", baslik)
    if "hata" in r: print("HATA", r["hata"]); return
    print([c["name"] for c in r.get("columnHeaders", [])])
    for row in r.get("rows", [])[:25]: print(row)
yaz("Kanal: trafik kaynagi (izlenme, dk)", q(metrics="views,estimatedMinutesWatched", dimensions="insightTrafficSourceType", sort="-views"))
yaz("Kanal: ulke", q(metrics="views,estimatedMinutesWatched,subscribersGained", dimensions="country", sort="-views", maxResults=10))
yaz("Kanal: yas/cinsiyet (izlenme %)", q(metrics="viewerPercentage", dimensions="ageGroup,gender", sort="-viewerPercentage"))
yaz("Kanal: gunluk izlenme/abone", q(metrics="views,subscribersGained,subscribersLost", dimensions="day", sort="day"))
yaz("Kanal: cihaz", q(metrics="views", dimensions="deviceType", sort="-views"))
liste = [x for x in json.load(open("yuklenenler.json", encoding="utf-8")) if x.get("kanal") == "finans"][-10:]
for x in liste:
    vid = x["youtube_id"]
    r = q(metrics="views", dimensions="day", filters=f"video=={vid}", sort="day")
    yaz(f"{x['video']} gunluk izlenme", r)
    r = q(metrics="views", dimensions="insightTrafficSourceType", filters=f"video=={vid}", sort="-views")
    yaz(f"{x['video']} kaynak", r)
    r = q(metrics="audienceWatchRatio,relativeRetentionPerformance", dimensions="elapsedVideoTimeRatio", filters=f"video=={vid}")
    if "rows" in r:
        print(f"== {x['video']} tutma egrisi (zaman orani, izleyici orani):", [(round(a[0], 2), round(a[1], 2)) for a in r["rows"][::10]])
