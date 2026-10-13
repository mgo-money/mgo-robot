# MGO robotunu GitHub'a tasir: depo olusturur, dosyalari yukler, anahtarlari sifreli kasaya koyar.
# GitHub anahtari panodan okunur, ekrana yazilmaz.
import base64
import json
import os
import subprocess
import sys

import requests

KLASOR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KLASOR)
import muhur  # noqa: E402

DEPO = "mgo-robot"
ATLA_KLASOR = {"videolar", "gecici", "__pycache__", ".git"}
ATLA_DOSYA = {"anahtar.txt", "pixabay.txt", "client_secret.json", "son_cikti.txt", "calisiyor.txt",
              "youtube_gorevi.json", "github_anahtar.txt"}
ATLA_ON = ("youtube_izin_", "instagram_")
UZANTI = {".py", ".json", ".mp3", ".wav", ".txt", ".yml", ".md"}


def mesaj(y):
    print(">> " + y, flush=True)


def pano():
    return subprocess.run(["powershell", "-NoProfile", "-Command", "Get-Clipboard"],
                          capture_output=True, text=True).stdout.strip()


def oku(ad):
    yol = os.path.join(KLASOR, ad)
    if not os.path.exists(yol):
        return None
    with open(yol, encoding="utf-8-sig") as f:
        return f.read().strip()


def main():
    yol = os.path.join(KLASOR, "github_anahtar.txt")
    anahtar = pano()
    if anahtar.startswith(("ghp_", "github_pat_")):
        with open(yol, "w") as f:
            f.write(anahtar)
        subprocess.run(["powershell", "-NoProfile", "-Command", "Set-Clipboard -Value ' '"])
    elif os.path.exists(yol):
        anahtar = oku("github_anahtar.txt")
    else:
        mesaj("HATA: Panoda GitHub anahtari yok (ghp_ ile baslamali).")
        return
    s = requests.Session()
    s.headers.update({"Authorization": f"Bearer {anahtar}", "Accept": "application/vnd.github+json",
                      "X-GitHub-Api-Version": "2022-11-28"})
    api = "https://api.github.com"
    ben = s.get(f"{api}/user").json()
    if "login" not in ben:
        mesaj("HATA: GitHub anahtari calismadi: " + str(ben.get("message")))
        return
    sahip = ben["login"]
    mesaj(f"GitHub hesabi: {sahip}")
    r = s.get(f"{api}/repos/{sahip}/{DEPO}")
    if r.status_code == 404:
        r = s.post(f"{api}/user/repos", json={"name": DEPO, "private": True, "auto_init": True,
                                             "description": "MGO otomatik video robotu"})
        if r.status_code >= 300:
            mesaj("HATA depo: " + r.text[:300]); return
        mesaj("Gizli depo olusturuldu: " + DEPO)
    # Dosyalari yukle
    sayi = 0
    for kok, klasorler, dosyalar in os.walk(KLASOR):
        klasorler[:] = [k for k in klasorler if k not in ATLA_KLASOR]
        for d in dosyalar:
            if d in ATLA_DOSYA or d.startswith(ATLA_ON) or os.path.splitext(d)[1].lower() not in UZANTI:
                continue
            tam = os.path.join(kok, d)
            goreli = os.path.relpath(tam, KLASOR).replace("\\", "/")
            if goreli.startswith("_github/"):
                goreli = ".github/" + goreli[len("_github/"):]
            with open(tam, "rb") as f:
                icerik = base64.b64encode(f.read()).decode()
            url = f"{api}/repos/{sahip}/{DEPO}/contents/{goreli}"
            eski = s.get(url)
            govde = {"message": f"yukle {goreli}", "content": icerik}
            if eski.status_code == 200:
                govde["sha"] = eski.json()["sha"]
            r = s.put(url, json=govde)
            if r.status_code >= 300:
                mesaj(f"   UYARI {goreli}: {r.text[:150]}")
            else:
                sayi += 1
    mesaj(f"{sayi} dosya yuklendi")
    # Gizli kasa
    pk = s.get(f"{api}/repos/{sahip}/{DEPO}/actions/secrets/public-key").json()
    acik = base64.b64decode(pk["key"])
    gizliler = {"ELEVENLABS_KEY": oku("anahtar.txt"), "PIXABAY_KEY": oku("pixabay.txt"),
                "YT_CLIENT_SECRET": oku("client_secret.json"),
                "YT_IZIN_MONEY": oku("youtube_izin_money.json"),
                "YT_IZIN_FINANS": oku("youtube_izin_finans.json"),
                "IG_MONEY": oku("instagram_money.json"), "IG_FINANS": oku("instagram_finans.json")}
    for ad, deger in gizliler.items():
        if not deger:
            mesaj(f"   UYARI: {ad} bulunamadi"); continue
        sifreli = base64.b64encode(muhur.muhurle(acik, deger.encode())).decode()
        r = s.put(f"{api}/repos/{sahip}/{DEPO}/actions/secrets/{ad}",
                  json={"encrypted_value": sifreli, "key_id": pk["key_id"]})
        mesaj(f"   kasa: {ad} {'tamam' if r.status_code < 300 else 'HATA ' + r.text[:100]}")
    mesaj(f"GITHUB KURULUMU BITTI: https://github.com/{sahip}/{DEPO}")


if __name__ == "__main__":
    main()
