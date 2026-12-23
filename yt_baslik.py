"""Yayindaki videonun sadece basligini degistirir: python yt_baslik.py <video_id> "<baslik>" """
import sys
import youtube_yukle as Y
vid, baslik = sys.argv[1], sys.argv[2][:100]
yt = Y.servis("finans")
sn = yt.videos().list(part="snippet", id=vid).execute()["items"][0]["snippet"]
sn["title"] = baslik
yt.videos().update(part="snippet", body={"id": vid, "snippet": {k: sn[k] for k in ("title", "description", "categoryId", "tags", "defaultLanguage") if k in sn}}).execute()
print("baslik guncellendi:", baslik)
