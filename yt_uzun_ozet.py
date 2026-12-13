"""Uzun videolarin toplam olcumu (yalniz okur)."""
import json, datetime as dt
import youtube_yukle as yy
from googleapiclient.discovery import build
k = yy.kimlik("finans")
an = build("youtubeAnalytics", "v2", credentials=k, cache_discovery=False)
bit = dt.date.today().isoformat()
liste = [x for x in json.load(open("yuklenenler.json", encoding="utf-8")) if x.get("kanal") == "finans" and x["video"].startswith("uzun")]
print("video | izlenme | ort.sure(sn) | ort.izlenen% | abone+ | izlenme dk")
for x in liste:
    try:
        r = an.reports().query(ids="channel==MINE", startDate="2026-11-01", endDate=bit,
            metrics="views,averageViewDuration,averageViewPercentage,subscribersGained,estimatedMinutesWatched",
            filters=f"video=={x['youtube_id']}").execute()
        print(x["video"], x["zaman"][:10], r.get("rows"))
    except Exception as e:
        print(x["video"], "HATA", str(e)[:150])
