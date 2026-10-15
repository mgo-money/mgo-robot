# GitHub'da her gun calisan akis (iki asama):
#   MOD=hazirla (13:00 TR): videolari yapar, kontrol icin kare-kare gorsel (kontrol/*.jpg) uretir, YAYINLAMAZ.
#   MOD=yayinla (17:35 TR): kontrolden gecen (onay.json'da "red" olmayan) videolari YouTube'a ve 18:00'de Instagram'a koyar.
import datetime as dt
import glob
import json
import os
import subprocess
import sys
import time

KLASOR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KLASOR)
TR = dt.timezone(dt.timedelta(hours=3))


def mesaj(y):
    onemli = any(k in y for k in ("HATA", "SORUN", "DENEME", "hazir ->", "kalite", "bulunamadi", "olusmadi"))
    print(("::notice::" if onemli and os.environ.get("GITHUB_ACTIONS") else "") + ">> " + y, flush=True)


def _yeniden_ac(kanal):
    yol = os.path.join(KLASOR, "metinler.json")
    with open(yol, encoding="utf-8") as f:
        m = json.load(f)
    son = [e for e in m if e["kanal"] == kanal and e.get("yapildi")][-1]
    son["yapildi"] = False
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(m, f, ensure_ascii=False, indent=2)


def video_yap(kanal, deneme=2):
    for i in range(deneme):
        once = {p: os.path.getmtime(p) for p in glob.glob(os.path.join(KLASOR, "videolar", f"{kanal}_*.mp4"))}
        r = subprocess.run([sys.executable, os.path.join(KLASOR, "robot.py"), kanal], capture_output=True, text=True)
        print(r.stdout[-3000:], r.stderr[-2000:], flush=True)
        yeni = [p for p in glob.glob(os.path.join(KLASOR, "videolar", f"{kanal}_*.mp4"))
                if os.path.getmtime(p) != once.get(p)]
        if not yeni:
            mesaj(f"{kanal}: video olusmadi")
            return None
        if "KALITE UYARISI" not in r.stdout:
            return os.path.basename(sorted(yeni)[-1])
        if i < deneme - 1:
            mesaj(f"{kanal}: kalite uyarisi, farkli goruntulerle tekrar deneniyor")
            _yeniden_ac(kanal)
    mesaj(f"{kanal}: kalite uyarisi devam ediyor, yuklenmeyecek (metin bir sonraki deneme icin geri acildi)")
    _yeniden_ac(kanal)
    return None


KANALLAR = ("money", "finans")


def bugun():
    return dt.datetime.now(TR).date()


def json_oku(ad, varsayilan=None):
    try:
        with open(os.path.join(KLASOR, ad), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return varsayilan


def json_yaz(ad, veri):
    with open(os.path.join(KLASOR, ad), "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=2)


def kontrol_gorseli(video_yolu, hedef):
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    r = subprocess.run([ff, "-i", video_yolu], capture_output=True, text=True)
    sure = 40.0
    for satir in r.stderr.splitlines():
        if "Duration" in satir:
            h, m, sn = satir.split("Duration:")[1].split(",")[0].strip().split(":")
            sure = int(h) * 3600 + int(m) * 60 + float(sn)
    os.makedirs(os.path.dirname(hedef), exist_ok=True)
    subprocess.run([ff, "-y", "-loglevel", "error", "-i", video_yolu, "-vf",
                    f"fps=14/{sure:.2f},scale=270:480,tile=7x2", "-frames:v", "1", "-q:v", "4", hedef])
    return round(sure, 1)


def hazirla(kanallar):
    import shutil
    tarih = bugun().isoformat()
    # 14 gunden eski kontrol gorsellerini temizle
    for p in glob.glob(os.path.join(KLASOR, "kontrol", "*.jpg")):
        try:
            if (bugun() - dt.date.fromisoformat(os.path.basename(p)[:10])).days > 14:
                os.remove(p)
        except Exception:
            pass
    for kanal in kanallar:
        v = video_yap(kanal)
        if not v:
            json_yaz(f"hazir_{kanal}.json", {"tarih": tarih, "video": None, "not": "video yapilamadi"})
            continue
        yol = os.path.join(KLASOR, "videolar", v)
        sure = kontrol_gorseli(yol, os.path.join(KLASOR, "kontrol", f"{tarih}_{kanal}.jpg"))
        cikti = os.path.join(KLASOR, "cikti", kanal)
        os.makedirs(cikti, exist_ok=True)
        for uz in (".mp4", ".json"):
            shutil.copy(os.path.splitext(yol)[0] + uz, cikti)
        bilgi = json_oku(os.path.join("videolar", os.path.splitext(v)[0] + ".json"), {})
        json_yaz(f"hazir_{kanal}.json", {"tarih": tarih, "video": v, "baslik": bilgi.get("baslik"), "sure": sure})
        mesaj(f"{kanal}: hazir -> {v} ({sure} sn), kontrol/{tarih}_{kanal}.jpg")


def artifact_indir(kanal):
    """Bugun hazirlanan videoyu GitHub artifact'tan indirir."""
    import io
    import zipfile
    import requests
    depo = os.environ.get("GITHUB_REPOSITORY")
    tok = os.environ.get("GH_TOKEN")
    ad = f"hazir-{bugun().isoformat()}-{kanal}"
    bas = {"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json"}
    r = requests.get(f"https://api.github.com/repos/{depo}/actions/artifacts", params={"name": ad, "per_page": 5},
                     headers=bas, timeout=30).json()
    arts = sorted(r.get("artifacts", []), key=lambda a: a["created_at"], reverse=True)
    if not arts:
        mesaj(f"{kanal}: bugun hazirlanmis video bulunamadi ({ad})")
        return False
    z = requests.get(arts[0]["archive_download_url"], headers=bas, timeout=300)
    zipfile.ZipFile(io.BytesIO(z.content)).extractall(os.path.join(KLASOR, "videolar"))
    return True


def kayitta(anahtar, video):
    return any(x.get("video") == video and x.get(anahtar) for x in json_oku("yuklenenler.json", []))


def yayinla():
    import youtube_yukle as yy
    tarih = bugun()
    saat = os.environ.get("YAYIN_SAATI", "18:00")
    yayin = dt.datetime.combine(tarih, dt.time.fromisoformat(saat), TR)
    onay = json_oku("onay.json", {}) or {}
    if onay.get("tarih") != tarih.isoformat():
        onay = {}
    durum = {"tarih": tarih.isoformat(), "youtube": {}, "instagram": {}, "kontrol": onay}
    hazir = {}
    for kanal in KANALLAR:
        h = json_oku(f"hazir_{kanal}.json", {}) or {}
        if h.get("tarih") != tarih.isoformat() or not h.get("video"):
            durum["youtube"][kanal] = "HATA (bugun video hazirlanmadi)"
            continue
        if str(onay.get(kanal, "")).startswith("red"):
            durum["youtube"][kanal] = "HATA (kontrolden gecmedi: " + str(onay.get(kanal)) + ")"
            continue
        if not artifact_indir(kanal):
            durum["youtube"][kanal] = "HATA (video dosyasi bulunamadi)"
            continue
        v = h["video"]
        if os.environ.get("DENEME") == "1":
            mesaj(f"DENEME: {kanal} indirildi, yukleme yapilmadi: " + str(os.path.exists(os.path.join(KLASOR, "videolar", v))))
            continue
        if not kayitta("youtube_id", v):
            gelecek = yayin if yayin > dt.datetime.now(TR) + dt.timedelta(minutes=15) else None
            yy.yukle(v, gelecek.isoformat() if gelecek else None)
        durum["youtube"][kanal] = "tamam" if kayitta("youtube_id", v) else "HATA"
        hazir[kanal] = v
    if hazir:
        bekle = (yayin - dt.datetime.now(TR)).total_seconds()
        if bekle > 0:
            mesaj(f"Instagram icin {int(bekle // 60)} dakika bekleniyor...")
            time.sleep(bekle)
    for kanal, v in hazir.items():
        if not kayitta("instagram_id", v):
            try:
                yy.ig_yukle(v, kanal)
            except Exception as e:
                mesaj(f"Instagram hatasi ({kanal}): {e}")
        durum["instagram"][kanal] = "tamam" if kayitta("instagram_id", v) else "HATA"
    json_yaz("son_durum.json", durum)
    if "HATA" in json.dumps(durum["youtube"]) or "HATA" in json.dumps(durum["instagram"]):
        mesaj("SORUN VAR: " + json.dumps(durum, ensure_ascii=False))
        sys.exit(1)


def main():
    mod = os.environ.get("MOD", "").strip()
    kanal = os.environ.get("KANAL", "").strip()
    kanallar = [kanal] if kanal in KANALLAR else list(KANALLAR)
    if mod == "hazirla":
        hazirla(kanallar)
    elif mod == "yayinla":
        yayinla()
    else:
        mesaj("MOD belirtilmedi (hazirla / yayinla)")
        sys.exit(1)


if __name__ == "__main__":
    main()
