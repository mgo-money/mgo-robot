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


SORUNLAR = []


def mesaj(y):
    if any(k in y for k in ("HATA", "SORUN", "KALITE", "kalite")):
        SORUNLAR.append(y[:200])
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


def ayni_metni_ac(kanal, video):
    """Video dosyasi kaybolduysa (or. YouTube'a yuklendi, Instagram kaldi) ayni metni tekrar sirabasi yapar."""
    vid_id = os.path.splitext(video)[0].split("_", 1)[-1]
    yol = os.path.join(KLASOR, "metinler.json")
    with open(yol, encoding="utf-8") as f:
        m = json.load(f)
    hedef = next((e for e in m if e["kanal"] == kanal and e["id"] == vid_id), None)
    if not hedef:
        return
    m.remove(hedef)
    hedef["yapildi"] = False
    ilk = next((i for i, e in enumerate(m) if e["kanal"] == kanal and not e.get("yapildi")), len(m))
    m.insert(ilk, hedef)
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(m, f, ensure_ascii=False, indent=2)


def video_yap(kanal, deneme=2, uyariyi_kabul=False):
    for i in range(deneme):
        once = {p: os.path.getmtime(p) for p in glob.glob(os.path.join(KLASOR, "videolar", f"{kanal}_*.mp4"))}
        r = subprocess.run([sys.executable, os.path.join(KLASOR, "robot.py"), kanal], capture_output=True, text=True)
        print(r.stdout[-3000:], r.stderr[-2000:], flush=True)
        for satir in r.stdout.splitlines():
            if "KALITE UYARISI" in satir:
                mesaj(f"{kanal}: {satir.strip()[:250]}")
        yeni = [p for p in glob.glob(os.path.join(KLASOR, "videolar", f"{kanal}_*.mp4"))
                if os.path.getmtime(p) != once.get(p)]
        if not yeni:
            mesaj(f"{kanal}: video olusmadi")
            return None
        if "KALITE UYARISI" not in r.stdout or (uyariyi_kabul and i == deneme - 1):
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


KANAL_AD = {"money": "MGO Money", "finans": "MGO Finans"}


def tg(yazi, foto=None):
    """Telegram bildirimi (deneme modunda gonderilmez, hata robotu durdurmaz)."""
    if os.environ.get("DENEME") == "1":
        return
    try:
        import telegram
        telegram.gonder(yazi, foto)
    except Exception as e:
        print(f">> Telegram: {e}")


def kayit_bul(anahtar, video):
    for x in json_oku("yuklenenler.json", []) or []:
        if x.get("video") == video and x.get(anahtar):
            return x
    return None


def metin_bul(video):
    """money_010.mp4 -> metinler.json'daki o metin"""
    kanal, mid = os.path.splitext(video)[0].split("_", 1)
    for m in json_oku("metinler.json", []) or []:
        if m.get("kanal") == kanal and m.get("id") == mid:
            return m
    return {"kanal": kanal, "id": mid, "baslik": "", "sahneler": []}


def _video_bilgisi(yol):
    import imageio_ffmpeg
    import re
    r = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-i", yol], capture_output=True, text=True)
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr)
    sure = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0
    boyut = re.search(r"Video: .*? (\d{3,4})x(\d{3,4})", r.stderr)
    return sure, ("Video:" in r.stderr), (int(boyut.group(1)), int(boyut.group(2))) if boyut else (1080, 1920)


def ilk_kareye_koy(video, kapak_yolu, sure=0.45):
    """Kapagi videonun ilk anina koyar (Shorts akisinda ilk gorulen kare kapak olur).
    Sonuc kontrol edilir; bir sorun varsa orijinal video aynen kalir."""
    import imageio_ffmpeg
    gecici = video + ".tmp.mp4"
    eski_sure, _, (g, y) = _video_bilgisi(video)
    r = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-i", video,
                        "-loop", "1", "-t", "1", "-i", kapak_yolu, "-filter_complex",
                        f"[1:v]scale={g}:{y},setsar=1,format=yuv420p[k];[0:v]setsar=1[v];"
                        f"[v][k]overlay=0:0:enable='lt(t,{sure})':eof_action=pass[out]",
                        "-map", "[out]", "-map", "0:a?", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                        "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", gecici],
                       capture_output=True, text=True)
    if r.returncode == 0 and os.path.exists(gecici):
        yeni_sure, video_var, _ = _video_bilgisi(gecici)
        if video_var and abs(yeni_sure - eski_sure) < 0.5:
            os.replace(gecici, video)
            return True
    mesaj("SORUN kapak videoya eklenemedi, video kapaksiz kullaniliyor: " + r.stderr[-200:])
    if os.path.exists(gecici):
        os.remove(gecici)
    return False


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


def hazirla(kanallar, zorla=False):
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
        SORUNLAR.clear()
        h = json_oku(f"hazir_{kanal}.json", {}) or {}
        if not zorla and os.environ.get("GITHUB_EVENT_NAME") == "schedule" and h.get("tarih") == tarih and h.get("video"):
            mesaj(f"{kanal}: bugunun videosu zaten hazir ({h['video']}), tekrar yapilmadi")
            continue
        v = video_yap(kanal)
        if not v:
            # Ilk metin olmadi: onu bugunluk kenara al, siradaki metni dene (metin kaybolmaz)
            yol_m = os.path.join(KLASOR, "metinler.json")
            with open(yol_m, encoding="utf-8") as f:
                m = json.load(f)
            ilk = next((e for e in m if e["kanal"] == kanal and not e.get("yapildi")), None)
            if ilk:
                ilk["yapildi"] = True
                with open(yol_m, "w", encoding="utf-8") as f:
                    json.dump(m, f, ensure_ascii=False, indent=2)
                mesaj(f"{kanal}: {ilk['id']} olmadi, siradaki metin deneniyor")
                v = video_yap(kanal, deneme=2, uyariyi_kabul=True)
                with open(yol_m, encoding="utf-8") as f:
                    m = json.load(f)
                for e in m:
                    if e["kanal"] == kanal and e["id"] == ilk["id"]:
                        e["yapildi"] = False  # ileride tekrar denenecek
                with open(yol_m, "w", encoding="utf-8") as f:
                    json.dump(m, f, ensure_ascii=False, indent=2)
        if not v:
            json_yaz(f"hazir_{kanal}.json", {"tarih": tarih, "video": None, "not": "video yapilamadi"})
            tg(f"⚠️ {KANAL_AD[kanal]}: bugünün videosu hazırlanamadı. Yayın saatinde robot tekrar deneyecek.")
            continue
        yol = os.path.join(KLASOR, "videolar", v)
        kapak_yolu = os.path.splitext(yol)[0] + "_kapak.jpg"
        try:
            import kapak
            kapak.kapak_yap(kanal, metin_bul(v), kapak_yolu)
            ilk_kareye_koy(yol, kapak_yolu)
            shutil.copy(kapak_yolu, os.path.join(KLASOR, "kontrol", f"{tarih}_{kanal}_kapak.jpg"))
        except Exception as e:
            mesaj(f"{kanal}: SORUN kapak yapilamadi: {str(e)[:200]}")
        sure = kontrol_gorseli(yol, os.path.join(KLASOR, "kontrol", f"{tarih}_{kanal}.jpg"))
        cikti = os.path.join(KLASOR, "cikti", kanal)
        os.makedirs(cikti, exist_ok=True)
        for uz in (".mp4", ".json", "_kapak.jpg"):
            if os.path.exists(os.path.splitext(yol)[0] + uz):
                shutil.copy(os.path.splitext(yol)[0] + uz, cikti)
        bilgi = json_oku(os.path.join("videolar", os.path.splitext(v)[0] + ".json"), {})
        if sure and sure > 34:
            mesaj(f"{kanal}: SORUN video uzun ({sure} sn, hedef 22-32) - metin kisaltilmali")
        json_yaz(f"hazir_{kanal}.json", {"tarih": tarih, "video": v, "baslik": bilgi.get("baslik"), "sure": sure,
                                          "sorun": list(SORUNLAR)})
        mesaj(f"{kanal}: hazir -> {v} ({sure} sn), kontrol/{tarih}_{kanal}.jpg")
        tg(f"🎬 {KANAL_AD[kanal]} bugünün videosu hazır ({sure} sn):\n{(bilgi.get('baslik') or '').replace(' #shorts', '')}\nYayın: {YAYIN_SAATLERI.get(kanal, '18:00')}",
           kapak_yolu if os.path.exists(kapak_yolu) else os.path.join(KLASOR, "kontrol", f"{tarih}_{kanal}.jpg"))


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


YAYIN_SAATLERI = {"finans": "18:00", "money": "22:00"}  # Money: ABD ogleden sonra / Ingiltere aksam


def yayinla(kanallar=KANALLAR):
    import youtube_yukle as yy
    tarih = bugun()
    if dt.datetime.now(TR).hour < 5:
        # Gece yarisindan sonra geciken yedek calisma: dunun videosunu tamamlar, yarininkine dokunmaz
        tarih = tarih - dt.timedelta(days=1)
        mesaj(f"gece calismasi: {tarih} gunu icin kontrol ediliyor")
    ozel = os.environ.get("YAYIN_SAATI", "").strip()
    saat = ozel or YAYIN_SAATLERI.get(kanallar[0], "18:00") if len(kanallar) == 1 else (ozel or "18:00")
    yayin = dt.datetime.combine(tarih, dt.time.fromisoformat(saat), TR)
    onay = json_oku("onay.json", {}) or {}
    if onay.get("tarih") != tarih.isoformat():
        onay = {}
    durum = json_oku("son_durum.json", {}) or {}
    if durum.get("tarih") != tarih.isoformat():
        durum = {"tarih": tarih.isoformat(), "youtube": {}, "instagram": {}}
    durum["kontrol"] = onay
    hazir = {}
    onceden = set()
    for kanal in kanallar:
        h = json_oku(f"hazir_{kanal}.json", {}) or {}
        hazir_simdi = False
        if h.get("tarih") != tarih.isoformat() or not h.get("video") or str(onay.get(kanal, "")).startswith("red"):
            # Her gun video sart: hazir degilse simdi yap
            mesaj(f"{kanal}: bugun icin onayli video yok, simdi hazirlaniyor")
            hazirla([kanal])
            h = json_oku(f"hazir_{kanal}.json", {}) or {}
            hazir_simdi = True
        if not h.get("video"):
            durum["youtube"][kanal] = "HATA (video yapilamadi)"
            continue
        if not hazir_simdi and not artifact_indir(kanal):
            mesaj(f"{kanal}: hazir video indirilemedi, ayni metinden yeniden yapiliyor")
            ayni_metni_ac(kanal, h["video"])
            hazirla([kanal], zorla=True)
            h = json_oku(f"hazir_{kanal}.json", {}) or {}
            if not h.get("video"):
                durum["youtube"][kanal] = "HATA (video yapilamadi)"
                continue
        v = h["video"]
        onceden |= {(kanal, a) for a in ("youtube_id", "instagram_id") if kayitta(a, v)}
        if os.environ.get("DENEME") == "1":
            mesaj(f"DENEME: {kanal} indirildi, yukleme yapilmadi: " + str(os.path.exists(os.path.join(KLASOR, "videolar", v))))
            continue
        for deneme in range(3):
            if kayitta("youtube_id", v):
                break
            gelecek = yayin if yayin > dt.datetime.now(TR) + dt.timedelta(minutes=3) else None
            try:
                yy.yukle(v, gelecek.isoformat() if gelecek else None)
            except Exception as e:
                mesaj(f"YouTube hatasi ({kanal}, deneme {deneme + 1}): {e}")
                time.sleep(30)
        durum["youtube"][kanal] = "tamam" if kayitta("youtube_id", v) else "HATA"
        hazir[kanal] = v
    if hazir:
        bekle = (yayin - dt.datetime.now(TR)).total_seconds()
        if bekle > 45 * 60:
            # Cok erken: beklersek GitHub 90 dk sinirina takilir. Instagram'i yayin sonrasi yedek calisma yukler.
            mesaj(f"Instagram yayin saatine {int(bekle // 60)} dk var; yedek calismaya birakildi")
            json_yaz("son_durum.json", durum)
            return
        if bekle > 0:
            mesaj(f"Instagram icin {int(bekle // 60)} dakika bekleniyor...")
            time.sleep(bekle)
    for kanal, v in hazir.items():
        for deneme in range(3):
            if kayitta("instagram_id", v):
                break
            try:
                yy.ig_yukle(v, kanal)
            except Exception as e:
                mesaj(f"Instagram hatasi ({kanal}, deneme {deneme + 1}): {e}")
            if not kayitta("instagram_id", v):
                time.sleep(60)
        durum["instagram"][kanal] = "tamam" if kayitta("instagram_id", v) else "HATA"
    json_yaz("son_durum.json", durum)
    yayin_bildir({y: {k: d for k, d in durum[y].items() if k in kanallar} for y in ("youtube", "instagram")},
                 hazir, onceden, dt.datetime.now(TR) < yayin + dt.timedelta(hours=1, minutes=45))
    bu = {k: (durum["youtube"].get(k), durum["instagram"].get(k)) for k in kanallar}
    if "HATA" in json.dumps(bu):
        mesaj("SORUN VAR: " + json.dumps(durum, ensure_ascii=False))
        sys.exit(1)


def yayin_bildir(durum, hazir, onceden, tekrar_var=True):
    """Yeni bir sey yayinlandiysa ya da sorun varsa Telegram'a yazar."""
    yeni, sorun = [], []
    for kanal, v in hazir.items():
        yt, ig = kayit_bul("youtube_id", v), kayit_bul("instagram_id", v)
        if yt and (kanal, "youtube_id") not in onceden:
            yeni.append(f"▶️ {KANAL_AD[kanal]} YouTube: https://youtube.com/shorts/{yt['youtube_id']}")
        if ig and (kanal, "instagram_id") not in onceden:
            yeni.append(f"📸 {KANAL_AD[kanal]} Instagram: {ig.get('link') or 'yayında'}")
    for yer in ("youtube", "instagram"):
        for kanal, d in durum[yer].items():
            if "HATA" in str(d):
                sorun.append(f"{KANAL_AD[kanal]} {'YouTube' if yer == 'youtube' else 'Instagram'}")
    for kanal in KANALLAR:
        if kanal not in hazir and kanal not in durum["youtube"]:
            pass
    yazi = ""
    if yeni:
        yazi = "✅ Yayında:\n" + "\n".join(yeni)
    if sorun:
        devam = ("2 saat içinde robot tekrar deneyecek." if tekrar_var
                 else "Robot tekrar denedi ama olmadı, Claude'a yaz.")
        yazi += ("\n\n" if yazi else "") + "⚠️ Yüklenemedi: " + ", ".join(sorun) + "\n" + devam
    if yazi:
        tg(yazi)


def main():
    mod = os.environ.get("MOD", "").strip()
    kanal = os.environ.get("KANAL", "").strip()
    kanallar = [kanal] if kanal in KANALLAR else list(KANALLAR)
    if mod == "hazirla":
        hazirla(kanallar)
    elif mod == "yayinla":
        yayinla(kanallar)
    elif mod == "gizle":
        import youtube_yukle as yy
        for v in os.environ.get("VIDEO", "").split(","):
            if v.strip():
                try:
                    yy.gizle(v.strip())
                except Exception as e:
                    mesaj(f"HATA gizleme ({v}): {str(e)[:200]}")
    elif mod == "aciklama_guncelle":
        import youtube_yukle as yy
        for v in os.environ.get("VIDEO", "").split(","):
            if v.strip():
                try:
                    yy.aciklama_guncelle(v.strip())
                except Exception as e:
                    mesaj(f"HATA aciklama ({v}): {str(e)[:200]}")
    elif mod == "kanal_guncelle":
        import youtube_yukle as yy
        for k in kanallar:
            try:
                yy.kanal_guncelle(k)
            except Exception as e:
                mesaj(f"HATA kanal aciklamasi ({k}): {str(e)[:200]}")
    elif mod == "ig_kuru":
        # Instagram'i yayinlamadan bastan sona dener (bugunun hazir videosuyla)
        import youtube_yukle as yy
        for k in kanallar:
            if not artifact_indir(k):
                continue
            vids = sorted(glob.glob(os.path.join(KLASOR, "videolar", f"{k}_*.mp4")), key=os.path.getmtime)
            if vids:
                yy.ig_yukle(os.path.basename(vids[-1]), k, kuru=True)
            # Kontrol: herkesin bildigi saglam bir ornek video Instagram'da isleniyor mu?
            import requests
            ig = json.load(open(os.path.join(KLASOR, f"instagram_{k}.json"), encoding="utf-8"))
            for url in ("https://download.samplelib.com/mp4/sample-5s.mp4",
                        "https://storage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4"):
                r = requests.post(f"{yy.IG_API}/{ig['user_id']}/media", data={
                    "media_type": "REELS", "video_url": url, "access_token": ig["token"]}, timeout=60).json()
                d = {}
                for _ in range(30):
                    if "id" not in r:
                        break
                    time.sleep(10)
                    d = requests.get(f"{yy.IG_API}/{r['id']}", params={"fields": "status_code,status",
                                                                      "access_token": ig["token"]}, timeout=30).json()
                    if d.get("status_code") in ("FINISHED", "ERROR"):
                        break
                yy.mesaj(f"Instagram kontrol ornegi {url[-30:]}: {r.get('error', d)}")
    else:
        mesaj("MOD belirtilmedi (hazirla / yayinla)")
        sys.exit(1)


if __name__ == "__main__":
    main()
