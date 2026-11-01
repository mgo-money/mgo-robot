"""YouTube izni yenileme (yorum yazma dahil). GitHub'da calisir, PC gerekmez.
  python yetki.py url            -> Google izin sayfasinin adresini yazar
  python yetki.py bitir <kod>    -> izin kodunu belirtece cevirir, test eder, sifreli depoya yazar"""
import json
import os
import sys
import urllib.parse

import requests

KLASOR = os.path.dirname(os.path.abspath(__file__))
KANAL = "finans"
YOL = os.path.join(KLASOR, f"youtube_izin_{KANAL}.json")
YONLENDIR = "http://localhost:8765/"


def kapsamlar():
    sys.path.insert(0, KLASOR)
    import youtube_yukle
    return youtube_yukle.KAPSAM_YENI


def oku():
    import yt_kasa
    yt_kasa.coz()
    with open(YOL, encoding="utf-8") as f:
        return json.load(f)


def url():
    k = oku()
    p = {"client_id": k["client_id"], "redirect_uri": YONLENDIR, "response_type": "code",
         "scope": " ".join(kapsamlar()), "access_type": "offline", "prompt": "consent", "state": "mgo"}
    adres = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode(p)
    print("::notice::IZIN_ADRESI " + adres)
    with open(os.environ.get("GITHUB_STEP_SUMMARY", os.devnull), "a", encoding="utf-8") as f:
        f.write(adres + "\n")


def bitir(kod):
    k = oku()
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "code": kod, "client_id": k["client_id"], "client_secret": k["client_secret"],
        "redirect_uri": YONLENDIR, "grant_type": "authorization_code"}, timeout=30)
    if r.status_code != 200:
        print("HATA: kod belirtece cevrilemedi:", r.text[:300])
        sys.exit(1)
    j = r.json()
    verilen = j.get("scope", "").split()
    gerekli = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.force-ssl"]
    eksik = [g for g in gerekli if g not in verilen]
    if eksik or not j.get("refresh_token"):
        print("HATA: izin eksik/yenileme anahtari yok:", eksik, bool(j.get("refresh_token")))
        sys.exit(1)
    k["token"] = j["access_token"]
    k["refresh_token"] = j["refresh_token"]
    k["scopes"] = verilen
    k.pop("expiry", None)
    with open(YOL, "w", encoding="utf-8") as f:
        json.dump(k, f)
    # test: kanali oku
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    yt = build("youtube", "v3", credentials=Credentials.from_authorized_user_file(YOL), cache_discovery=False)
    ad = [c["snippet"]["title"] for c in yt.channels().list(part="snippet", mine=True).execute().get("items", [])]
    print("Baglanan kanal:", ad)
    if not ad:
        print("HATA: kanal bulunamadi, kayit yapilmadi")
        sys.exit(1)
    import yt_kasa
    yt_kasa.sifrele()
    print("TAMAM: yeni izin sifreli depoya yazildi")


if __name__ == "__main__":
    url() if sys.argv[1] == "url" else bitir(sys.argv[2])
