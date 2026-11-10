"""Son videolarin YouTube durumu (gizlilik, yukleme, kisitlama, izlenme)."""
import json, youtube_yukle as yy
yt = yy.servis("finans")
liste = [x for x in json.load(open("yuklenenler.json", encoding="utf-8")) if x.get("kanal") == "finans"][-5:]
r = yt.videos().list(part="status,statistics,snippet,contentDetails", id=",".join(x["youtube_id"] for x in liste)).execute()
for v in r["items"]:
    s = v["status"]; st = v["statistics"]
    print(v["id"], v["snippet"]["title"][:40], "|", s.get("privacyStatus"), s.get("uploadStatus"), s.get("rejectionReason", ""), s.get("failureReason", ""),
          "| yayin:", v["snippet"].get("publishedAt"), "| izlenme", st.get("viewCount"), "| sure", v["contentDetails"].get("duration"),
          "| kisit:", v["contentDetails"].get("regionRestriction"), v["contentDetails"].get("contentRating"))
