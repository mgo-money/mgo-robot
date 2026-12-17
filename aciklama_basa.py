"""Yayindaki videonun aciklamasinin EN USTUNE bir satir ekler (zaten varsa tekrar eklemez).
Kullanim: python aciklama_basa.py <video_adi.mp4> "<satir>" """
import json
import os
import sys
import youtube_yukle as yy

video, satir = sys.argv[1], sys.argv[2]
with open(os.path.join(yy.KLASOR, "yuklenenler.json"), encoding="utf-8") as f:
    kayit = next(x for x in json.load(f) if x.get("video") == video and x.get("youtube_id"))
yt = yy.servis(kayit["kanal"])
v = yt.videos().list(part="snippet,status", id=kayit["youtube_id"]).execute()["items"][0]
sn = v["snippet"]
yy.mesaj(f"Durum: {v['status']['privacyStatus']} | {kayit['youtube_id']}")
if satir not in sn.get("description", ""):
    sn["description"] = (satir + "\n\n" + sn.get("description", ""))[:4950]
    yt.videos().update(part="snippet", body={"id": kayit["youtube_id"], "snippet": {
        k: sn[k] for k in ("title", "description", "categoryId", "tags", "defaultLanguage") if k in sn}}).execute()
    yy.mesaj("ACIKLAMA guncellendi: satir en uste eklendi")
else:
    yy.mesaj("Satir zaten var, degistirilmedi")
yy.mesaj("Ilk satirlar: " + sn["description"][:160].replace("\n", " / "))
