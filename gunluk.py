# GitHub'da her gun calisan akis (iki asama):
#   MOD=hazirla (13:00 TR): videolari yapar, kontrol icin kare-kare gorsel (kontrol/*.jpg) uretir, YAYINLAMAZ.
#   MOD=yayinla (17:23 TR / 21:23 TR): kontrolden gecen (onay.json'da "red" olmayan) videolari YouTube'a planli yukler.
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


def _yuklenmisleri_kapat(kanal):
    """YouTube'a zaten yuklenmis metinleri 'yapildi' yapar: ayni konu bir daha hazirlanmaz."""
    ids = {os.path.splitext(x["video"])[0].split("_", 1)[-1]
           for x in json_oku("yuklenenler.json", []) or []
           if x.get("kanal") == kanal and x.get("youtube_id") and x.get("video")}
    yol = os.path.join(KLASOR, "metinler.json")
    with open(yol, encoding="utf-8") as f:
        m = json.load(f)
    degisti = False
    for e in m:
        if e["kanal"] == kanal and e["id"] in ids and not e.get("yapildi"):
            e["yapildi"] = True
            degisti = True
            mesaj(f"{kanal}: {e['id']} zaten YouTube'da, tekrar yapilmayacak")
    if degisti:
        with open(yol, "w", encoding="utf-8") as f:
            json.dump(m, f, ensure_ascii=False, indent=2)


def ayni_metni_ac(kanal, video):
    """Video dosyasi kaybolduysa ayni metni tekrar sirabasi yapar."""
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
    _yuklenmisleri_kapat(kanal)
    # Metinde "uyari_kabul": true varsa kalite uyarisi (ornek: bilerek koyu gorsel) videoyu engellemez
    try:
        with open(os.path.join(KLASOR, "metinler.json"), encoding="utf-8") as f:
            _ilk = next((e for e in json.load(f) if e["kanal"] == kanal and not e.get("yapildi")), None)
        if _ilk and _ilk.get("uyari_kabul"):
            uyariyi_kabul, deneme = True, 1
    except Exception:
        pass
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
        # Sadece AZ ONCE yapilan metni geri ac (listedeki son 'yapildi' degil: o baska, yuklenmis bir konu olabilir)
        if i < deneme - 1:
            mesaj(f"{kanal}: kalite uyarisi, farkli goruntulerle tekrar deneniyor")
            ayni_metni_ac(kanal, os.path.basename(sorted(yeni)[-1]))
    mesaj(f"{kanal}: kalite uyarisi devam ediyor, yuklenmeyecek (metin bir sonraki deneme icin geri acildi)")
    ayni_metni_ac(kanal, os.path.basename(sorted(yeni)[-1]))
    return None


KANALLAR = ("finans",)  # MGO Money durduruldu (Mustafa karari 2026-10-29): video yok, duzenleme yok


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


def karanlik_kontrol(video_yolu):
    """Yuklemeden once: ilk kare (kapak) ve video boyunca siyah/cok karanlik ekran var mi? Sorun listesi dondurur."""
    import imageio_ffmpeg
    import re
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    sorunlar = []
    # 1) Ilk kare parlakligi (kapak siyah kalmasin)
    try:
        from PIL import Image, ImageStat
        kare = video_yolu + ".ilk.png"
        subprocess.run([ff, "-y", "-loglevel", "error", "-i", video_yolu, "-frames:v", "1", kare], capture_output=True)
        if os.path.exists(kare):
            gri = Image.open(kare).convert("L")
            ort, sapma = ImageStat.Stat(gri).mean[0], ImageStat.Stat(gri).stddev[0]
            os.remove(kare)
            if ort < 22 or sapma < 8:
                sorunlar.append(f"ilk kare (kapak) cok karanlik/duz (parlaklik {ort:.0f}, kontrast {sapma:.0f})")
    except Exception as e:
        mesaj(f"Not: ilk kare kontrolu yapilamadi ({e})")
    # 2) Siyah ekran bolumleri
    try:
        r = subprocess.run([ff, "-hide_banner", "-i", video_yolu, "-vf", "blackdetect=d=0.35:pix_th=0.10", "-an", "-f", "null", "-"],
                           capture_output=True, text=True)
        for m in re.finditer(r"black_start:([\d.]+) black_end:([\d.]+)", r.stderr):
            sorunlar.append(f"siyah ekran {float(m.group(1)):.1f}-{float(m.group(2)):.1f} sn")
    except Exception as e:
        mesaj(f"Not: siyah ekran kontrolu yapilamadi ({e})")
    return sorunlar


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
        if not v and h.get("tarih") == tarih and h.get("video"):
            # Bugun zaten hazir video var (ikinci/yedek calisma yeni metin bulamadi): hazir kaydi ASLA bosaltilmaz (23 Kasim hatasi)
            mesaj(f"{kanal}: bugunun hazir videosu korunuyor ({h['video']}), ikinci calisma kaydi bozmadi")
            continue
        if not v:
            json_yaz(f"hazir_{kanal}.json", {"tarih": tarih, "video": None, "not": "video yapilamadi"})
            tg(f"⚠️ {KANAL_AD[kanal]}: bugünün videosu hazırlanamadı. Yayın saatinde robot tekrar deneyecek.")
            continue
        yol = os.path.join(KLASOR, "videolar", v)
        kapak_yolu = os.path.splitext(yol)[0] + "_kapak.jpg"
        try:
            import kapak
            _m = metin_bul(v)
            if _m.get("format") == "v2":
                import yeni_video
                yeni_video.kapak_yap(_m, kapak_yolu)
            else:
                kapak.kapak_yap(kanal, _m, kapak_yolu)
            ilk_kareye_koy(yol, kapak_yolu)
            for _k in karanlik_kontrol(yol):
                mesaj(f"{kanal}: SORUN karanlik/siyah ekran kontrolu: {_k}")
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
        if sure and sure > 61:
            mesaj(f"{kanal}: SORUN video uzun ({sure} sn, en fazla 60 sn) - metin kisaltilmali")
        json_yaz(f"hazir_{kanal}.json", {"tarih": tarih, "video": v, "baslik": bilgi.get("baslik"), "sure": sure,
                                          "sorun": list(SORUNLAR)})
        mesaj(f"{kanal}: hazir -> {v} ({sure} sn), kontrol/{tarih}_{kanal}.jpg")
        kontrol_resmi = os.path.join(KLASOR, "kontrol", f"{tarih}_{kanal}.jpg")
        tg(f"🎬 {KANAL_AD[kanal]} bugünün videosu hazır ({sure} sn):\n{(bilgi.get('baslik') or '').replace(' #shorts', '')}\n\n"
           f"Kapak ve sahneler konuyla alakalı mı? Beğenmezsen ({kanal}) şunu yaz: red {kanal}\n"
           f"Bir şey yazmazsan {YAYIN_SAATLERI.get(kanal, '18:00')} yayını için yüklenir.",
           kapak_yolu if os.path.exists(kapak_yolu) else kontrol_resmi)
        if os.path.exists(kontrol_resmi) and os.path.exists(kapak_yolu):
            tg("👆 Üstte kapak, altta videonun sahneleri:", kontrol_resmi)
        tg_video("▶️ Videonun kendisi (sesli): " + (bilgi.get("baslik") or "").replace(" #shorts", ""), yol)


def tg_video(yazi, video):
    """Hazir videoyu Telegram'a yollar (deneme modunda yollanmaz, hata robotu durdurmaz)."""
    if os.environ.get("DENEME") == "1":
        return
    try:
        import telegram
        telegram.gonder_video(yazi, video)
    except Exception as e:
        print(f">> Telegram video: {e}")


def telegram_red_oku(tarih):
    """Mustafa Telegram'dan 'red finans' / 'red money' / 'red' yazdiysa o kanallari onay.json'a 'red' yazar."""
    try:
        import telegram
        reds = telegram.red_mesajlari(tarih)
    except Exception as e:
        print(f">> Telegram red okuma: {e}")
        return
    if not reds:
        return
    onay = json_oku("onay.json", {}) or {}
    if onay.get("tarih") != tarih.isoformat():
        onay = {"tarih": tarih.isoformat()}
    for kanal in reds:
        if not str(onay.get(kanal, "")).startswith("red"):
            onay[kanal] = "red (telegram)"
            tg(f"♻️ {KANAL_AD[kanal]}: reddettin, yeni bir video hazırlıyorum, hazır olunca tekrar göndereceğim.")
    json_yaz("onay.json", onay)


def artifact_indir(kanal, tarih=None):
    """Bugun hazirlanan videoyu GitHub artifact'tan indirir."""
    import io
    import zipfile
    import requests
    depo = os.environ.get("GITHUB_REPOSITORY")
    tok = os.environ.get("GH_TOKEN")
    ad = f"hazir-{(tarih or bugun()).isoformat()}-{kanal}"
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


YAYIN_SAATLERI = {"finans": "18:00", "money": "01:00"}  # finans 18:30: Mustafa karari 2026-11-07 (once 19:00) (izleyici zirvesi 20-22)  # Money: ABD Dogu 18:00 = TR 01:00, gece yarisindan SONRA (Mustafa karari 2026-10-26)


def yayinla(kanallar=KANALLAR):
    import youtube_yukle as yy
    tarih = bugun()
    gece = dt.datetime.now(TR).hour < 5
    if gece:
        # Gece yarisindan sonra geciken yedek calisma: dunun videosunu tamamlar, yarininkine dokunmaz
        tarih = tarih - dt.timedelta(days=1)
        mesaj(f"gece calismasi: {tarih} gunu icin kontrol ediliyor")
    ozel = os.environ.get("YAYIN_SAATI", "").strip()
    saat = ozel or YAYIN_SAATLERI.get(kanallar[0], "19:00") if len(kanallar) == 1 else (ozel or "19:00")
    yayin = dt.datetime.combine(tarih, dt.time.fromisoformat(saat), TR)
    if dt.time.fromisoformat(saat) < dt.time(5, 0):
        yayin += dt.timedelta(days=1)   # gece yarisindan sonraki yayin saati: videonun gunu + 1 gun
    telegram_red_oku(tarih)
    onay = json_oku("onay.json", {}) or {}
    if onay.get("tarih") != tarih.isoformat():
        onay = {}
    durum = json_oku("son_durum.json", {}) or {}
    if durum.get("tarih") != tarih.isoformat():
        durum = {"tarih": tarih.isoformat(), "youtube": {}}
    durum["kontrol"] = onay
    hazir = {}
    onceden = set()
    for kanal in kanallar:
        h = json_oku(f"hazir_{kanal}.json", {}) or {}
        hazir_simdi = False
        if gece:
            # Gece (00-05 TR) hicbir sey yuklenmez/hazirlanmaz: yayin saati disinda yukleme yapilmasin (Mustafa, 19 Kasim).
            # Dunun videosu zaten yuklendiyse is yok; degilse sabah/gunduz calismalari halleder, bugunun hazir videosuna dokunulmaz.
            mesaj(f"{kanal}: gece calismasi, yukleme yapilmiyor (yayin saati disinda)")
            durum["youtube"][kanal] = "tamam"
            continue
        if str(onay.get(kanal, "")).startswith("atla"):
            # "atla" = bugun bu kanal icin hicbir Short yapilmaz/yuklenmez (Mustafa, 19 Aralik; "red" ise yeni video uretir)
            mesaj(f"{kanal}: bugun atlandi (Mustafa istegi), video hazirlanmiyor/yuklenmiyor")
            durum["youtube"][kanal] = "tamam"
            continue
        if h.get("tarih") != tarih.isoformat() or not h.get("video") or str(onay.get(kanal, "")).startswith("red"):
            # Her gun video sart: hazir degilse simdi yap
            mesaj(f"{kanal}: bugun icin onayli video yok, simdi hazirlaniyor")
            hazirla([kanal])
            h = json_oku(f"hazir_{kanal}.json", {}) or {}
            hazir_simdi = True
        if not h.get("video"):
            durum["youtube"][kanal] = "HATA (video yapilamadi)"
            continue
        if h.get("video") and kayitta("youtube_id", h["video"]):
            # Bu video zaten yuklendi: indirme/yeniden uretme yok (gece yarisindan sonraki yedek calismalar icin)
            mesaj(f"{kanal}: {h['video']} zaten yuklenmis, yapilacak is yok")
            durum["youtube"][kanal] = "tamam"
            continue
        _yol_v = os.path.join(KLASOR, "videolar", h["video"])
        _dosya_var = os.path.exists(_yol_v) and os.path.exists(os.path.splitext(_yol_v)[0] + ".json")
        if not (hazir_simdi and _dosya_var) and not artifact_indir(kanal, tarih):
            mesaj(f"{kanal}: hazir video indirilemedi, ayni metinden yeniden yapiliyor")
            ayni_metni_ac(kanal, h["video"])
            hazirla([kanal], zorla=True)
            h = json_oku(f"hazir_{kanal}.json", {}) or {}
            if not h.get("video"):
                durum["youtube"][kanal] = "HATA (video yapilamadi)"
                continue
        v = h["video"]
        _km = metin_bul(v)
        if _km.get("kapak_yenile") and _km.get("format") == "v2" and not hazir_simdi:
            # Kapak sonradan duzeltildi (Mustafa istegi): video yeniden uretilmez, yalniz kapak yenilenir
            try:
                import yeni_video
                _vy = os.path.join(KLASOR, "videolar", v)
                _ky = os.path.splitext(_vy)[0] + "_kapak.jpg"
                yeni_video.kapak_yap(_km, _ky)
                ilk_kareye_koy(_vy, _ky)
                tg("🖼️ Kapak düzeltildi, video bu kapakla yayınlanacak:", _ky)
            except Exception as e:
                mesaj(f"{kanal}: SORUN kapak yenilenemedi (eski kapak kalir): {str(e)[:200]}")
        onceden |= {(kanal, a) for a in ("youtube_id",) if kayitta(a, v)}
        if os.environ.get("DENEME") == "1":
            mesaj(f"DENEME: {kanal} indirildi, yukleme yapilmadi: " + str(os.path.exists(os.path.join(KLASOR, "videolar", v))))
            continue
        # Planli yayin YOK (Mustafa karari 2026-10-24): video yayin saatinde DIREKT herkese acik yuklenir.
        # Robot erken calisirsa yayin saatine kadar bekler; gec calisirsa hemen yukler.
        if not kayitta("youtube_id", v):
            bekle = (yayin - dt.datetime.now(TR)).total_seconds() - 40  # yukleme ~40 sn surer
            if bekle > 50 * 60:
                mesaj(f"{kanal}: yayin saatine {int(bekle / 60)} dk var, bu calisma yuklemiyor (sonraki calisma yukler)")
                continue
            if bekle > 0:
                mesaj(f"{kanal}: yayin saatini bekliyor ({int(bekle)} sn)")
                time.sleep(bekle)
        for deneme in range(3):
            if kayitta("youtube_id", v):
                break
            try:
                yy.yukle(v, None)
            except Exception as e:
                mesaj(f"YouTube hatasi ({kanal}, deneme {deneme + 1}): {e}")
                time.sleep(30)
        durum["youtube"][kanal] = "tamam" if kayitta("youtube_id", v) else "HATA"
        hazir[kanal] = v
    json_yaz("son_durum.json", durum)
    yayin_bildir({"youtube": {k: d for k, d in durum["youtube"].items() if k in kanallar}},
                 hazir, onceden, dt.datetime.now(TR) < yayin + dt.timedelta(hours=1, minutes=45))
    if "HATA" in json.dumps({k: durum["youtube"].get(k) for k in kanallar}):
        mesaj("SORUN VAR: " + json.dumps(durum, ensure_ascii=False))
        sys.exit(1)


def yayin_bildir(durum, hazir, onceden, tekrar_var=True):
    """Yeni bir sey yayinlandiysa ya da sorun varsa Telegram'a yazar."""
    yeni, sorun = [], []
    for kanal, v in hazir.items():
        yt = kayit_bul("youtube_id", v)
        if yt and (kanal, "youtube_id") not in onceden:
            yeni.append(f"▶️ {KANAL_AD[kanal]} YouTube: https://youtube.com/shorts/{yt['youtube_id']}")
    for kanal, d in durum["youtube"].items():
        if "HATA" in str(d):
            sorun.append(f"{KANAL_AD[kanal]} YouTube")
    yazi = ""
    if yeni:
        yazi = "✅ Yayında:\n" + "\n".join(yeni)
    if sorun:
        devam = ("2 saat içinde robot tekrar deneyecek." if tekrar_var
                 else "Robot tekrar denedi ama olmadı, Claude'a yaz.")
        yazi += ("\n\n" if yazi else "") + "⚠️ Yüklenemedi: " + ", ".join(sorun) + "\n" + devam
    if yazi:
        tg(yazi)


def atlanacak_gun():
    """atla_gunler.json'daki tarihlerde (YYYY-AA-GG) video uretilmez/yuklenmez (Mustafa karari, ses kredisi icin)."""
    tarih = bugun()
    if dt.datetime.now(TR).hour < 5:
        tarih -= dt.timedelta(days=1)   # gece yarisindan sonraki yedek calisma onceki gunun isidir
    liste = (json_oku("atla_gunler.json", {}) or {}).get("gunler", [])
    return tarih.isoformat() if tarih.isoformat() in liste else None


def main():
    mod = os.environ.get("MOD", "").strip()
    kanal = os.environ.get("KANAL", "").strip()
    if mod in ("hazirla", "yayinla") and kanal in ("", "finans") and os.environ.get("DENEME") != "1":
        try:
            import uzun_canli
            (uzun_canli.onizleme if mod == "hazirla" else uzun_canli.yayinla)()
        except Exception as e:
            mesaj(f"HATA uzun_canli ({mod}): {str(e)[:200]}")
    if mod in ("hazirla", "yayinla"):
        gun = atlanacak_gun()
        if gun:
            mesaj(f"{gun} atlama listesinde: bugun video uretilmiyor ve yuklenmiyor (hata degil).")
            return
    # GitHub zamanli calismalari saatler sonra gec tetikleyebiliyor (22 Kasim: gece 23:42 ve 00:00'da video yuklendi).
    # Zamanli (otomatik) calismalar sadece kendi saat araliginda islem yapar; elle baslatilanlar etkilenmez.
    if os.environ.get("GITHUB_EVENT_NAME") == "schedule":
        saat = dt.datetime.now(TR).hour + dt.datetime.now(TR).minute / 60
        pencere = {"yayinla": (17.0, 20.6), "hazirla": (13.0, 14.2), "istatistik": (9.0, 10.5)}.get(mod)
        if pencere and not (pencere[0] <= saat <= pencere[1]):
            mesaj(f"Zamanli calisma {saat:.1f} TR'de geldi ({mod} penceresi {pencere[0]}-{pencere[1]} disinda): hicbir sey yapilmadi.")
            return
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
    elif mod == "kapak_degistir":
        import youtube_yukle as yy
        import kapak
        for v in os.environ.get("VIDEO", "").split(","):
            v = v.strip()
            if not v:
                continue
            try:
                m = metin_bul(v)
                yol = os.path.join(KLASOR, "kontrol", f"{os.path.splitext(v)[0]}_yeni_kapak.jpg")
                if m.get("format") == "v2":
                    import yeni_video
                    yeni_video.kapak_yap(m, yol)
                else:
                    kapak.kapak_yap(m["kanal"], m, yol)
                yy.kapak_degistir(v, yol)
                tg(f"🖼️ {KANAL_AD.get(m['kanal'], m['kanal'])}: {v} videosunun kapağı değiştirildi.", yol)
            except Exception as e:
                mesaj(f"HATA kapak degistirme ({v}): {str(e)[:200]}")
    elif mod == "aciklama_guncelle":
        import youtube_yukle as yy
        for v in os.environ.get("VIDEO", "").split(","):
            if v.strip():
                try:
                    yy.aciklama_guncelle(v.strip())
                except Exception as e:
                    mesaj(f"HATA aciklama ({v}): {str(e)[:200]}")
    elif mod == "liste_sil":
        import youtube_yukle as yy
        for k in kanallar:
            try:
                yy.listeleri_sil(k)
            except Exception as e:
                mesaj(f"HATA liste silme ({k}): {str(e)[:200]}")
    elif mod == "kanal_guncelle":
        import youtube_yukle as yy
        for k in kanallar:
            try:
                yy.kanal_guncelle(k)
            except Exception as e:
                mesaj(f"HATA kanal aciklamasi ({k}): {str(e)[:200]}")
    else:
        mesaj("MOD belirtilmedi (hazirla / yayinla)")
        sys.exit(1)


if __name__ == "__main__":
    main()
