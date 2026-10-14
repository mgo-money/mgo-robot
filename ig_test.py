# Instagram baglanti testi: anahtar gostermeden hatayi yazar
import json, os, requests
for k in ("money", "finans"):
    try:
        ig = json.load(open(f"instagram_{k}.json", encoding="utf-8"))
        print(k, "alanlar:", sorted(ig.keys()), "token uzunluk:", len(ig.get("token", "")))
        r = requests.get("https://graph.instagram.com/v21.0/me",
                         params={"fields": "user_id,username,followers_count", "access_token": ig["token"]}, timeout=30)
        print(k, "me ->", r.status_code, r.text[:300].replace(ig["token"], "***"))
        r = requests.get(f"https://graph.instagram.com/v21.0/{ig.get('user_id')}/media",
                         params={"fields": "id", "limit": 2, "access_token": ig["token"]}, timeout=30)
        print(k, "media ->", r.status_code, r.text[:300].replace(ig["token"], "***"))
    except Exception as e:
        print(k, "HATA", type(e).__name__, str(e)[:200])
for u in ["https://litterbox.catbox.moe/", "https://tmpfiles.org/"]:
    try:
        print(u, requests.get(u, timeout=20).status_code)
    except Exception as e:
        print(u, "HATA", e)
