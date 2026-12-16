import sys, youtube_yukle as yy
yt = yy.servis("finans")
ids = sys.argv[1:]
for v in yt.videos().list(part="snippet,statistics,status", id=",".join(ids)).execute()["items"]:
    s = v["statistics"]
    print("STAT", v["id"], v["snippet"]["title"][:60], "| yayin:", v["snippet"]["publishedAt"], "|", v["status"]["privacyStatus"],
          "| izlenme:", s.get("viewCount"), "begeni:", s.get("likeCount"), "yorum:", s.get("commentCount"))
