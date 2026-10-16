# MGO YouTube yukleyici
# youtube_gorevi.json ile calisir:
#   {"islem": "baglan", "kanal": "finans"}               -> kanala bir kerelik izin
#   {"islem": "yukle", "video": "finans_003.mp4"}        -> videoyu GIZLI olarak yukler
# Videolar her zaman "gizli" yuklenir; yayinlamak sahibinin onayina kalir.

import json
import os
import time

KLASOR = os.path.dirname(os.path.abspath(__file__))
SIR_DOSYASI = os.path.join(KLASOR, "client_secret.json")
KAPSAM = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube.readonly"]
# Yeni izinde istenenler: video yonetimi (baslik/gorunurluk) + izlenme analizi (izleyici ne zaman kaydirdi)
KAPSAM_YENI = KAPSAM + ["https://www.googleapis.com/auth/youtube",
                        "https://www.googleapis.com/auth/yt-analytics.readonly"]


def mesaj(yazi):
    if os.environ.get("MOD") == "ig_kuru":
        with open(os.path.join(KLASOR, "ig_sonuc.txt"), "a", encoding="utf-8") as f:
            f.write(time.strftime("%H:%M:%S ") + yazi + "\n")
    onemli = any(k in yazi for k in ("HATA", "YUKLENDI", "INSTAGRAM", "litterbox", "tmpfiles", "gecici", "Instagram", "KAPAK", "dogrudan", "KANAL", "oynatma"))
    print(("::notice::" if onemli and os.environ.get("GITHUB_ACTIONS") else "") + ">> " + yazi, flush=True)


def token_yolu(kanal):
    return os.path.join(KLASOR, f"youtube_izin_{kanal}.json")


def kimlik(kanal, yeni_izin=False):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow

    yol = token_yolu(kanal)
    k = None
    if os.path.exists(yol) and not yeni_izin:
        k = Credentials.from_authorized_user_file(yol)
    if k and k.valid:
        return k
    if k and k.expired and k.refresh_token:
        try:
            k.refresh(Request())
        except Exception:
            k = None
    if (not k or not k.valid) and os.environ.get("GITHUB_ACTIONS"):
        raise RuntimeError(f"HATA: YouTube izni gecersiz ({kanal}) - Mustafa'nin PC'den yeniden izin vermesi gerekiyor")
    if not k or not k.valid:
        mesaj("Tarayici aciliyor: Google hesabini sec, sonra DOGRU KANALI sec ve izin ver.")
        akis = InstalledAppFlow.from_client_secrets_file(SIR_DOSYASI, KAPSAM_YENI)
        k = akis.run_local_server(port=0, open_browser=True, prompt="consent", timeout_seconds=900,
                                  authorization_prompt_message="",
                                  success_message="Tamam! MGO robotu kanala baglandi. Bu sekmeyi kapatabilirsin.")
    with open(yol, "w", encoding="utf-8") as f:
        f.write(k.to_json())
    return k


def servis(kanal, yeni_izin=False):
    from googleapiclient.discovery import build
    return build("youtube", "v3", credentials=kimlik(kanal, yeni_izin), cache_discovery=False)


def baglan(kanal):
    yt = servis(kanal, yeni_izin=True)
    cevap = yt.channels().list(part="snippet", mine=True).execute()
    kanallar = [c["snippet"]["title"] for c in cevap.get("items", [])]
    with open(os.path.join(KLASOR, f"youtube_kanal_{kanal}.txt"), "w", encoding="utf-8") as f:
        f.write(", ".join(kanallar))
    mesaj(f"Baglanan kanal ({kanal}): {', '.join(kanallar) or 'BULUNAMADI'}")


CAGRI = {
    "finans": ("Gerçekten parayı, para yönetimini ve para kazanmayı öğrenmek istiyorsan bu yolda bana eşlik et. "
               "Abone olmayı ve like atmayı unutma! 💰"),
    "money": ("If you really want to learn money, how to manage it and how to make more of it, come along for the "
              "ride. Don't forget to subscribe and hit like! 💰"),
}
IG_CAGRI = {
    "finans": "Parayı gerçekten öğrenmek ve kazanmak istiyorsan takip et, bu yolda birlikte ilerleyelim. 💰",
    "money": "Follow along if you really want to learn money and make more of it. 💰",
}
UYARI = {"finans": "Eğitim amaçlıdır, yatırım tavsiyesi değildir.", "money": "Educational only, not financial advice."}


def _metin(kanal, video_adi):
    mid = os.path.splitext(video_adi)[0].split("_", 1)[1]
    try:
        with open(os.path.join(KLASOR, "metinler.json"), encoding="utf-8") as f:
            return next((m for m in json.load(f) if m.get("kanal") == kanal and m.get("id") == mid), {})
    except Exception:
        return {}


def aciklamalar(kanal, video_adi, bilgi):
    """YouTube aciklamasi ve Instagram yazisi: konunun uzun ve ilgi cekici anlatimi + cagri + etiketler."""
    m = _metin(kanal, video_adi)
    uzun = (m.get("uzun_aciklama") or m.get("aciklama") or " ".join(
        s.get("konusma", "") for s in m.get("sahneler", [])[:-1])).strip()
    etiketler = list(dict.fromkeys((m.get("etiketler") or []) + (bilgi.get("etiketler") or [])))[:6]
    hash_ = " ".join("#" + e.replace(" ", "").replace("-", "") for e in etiketler)
    yt = f"{uzun}\n\n{CAGRI[kanal]}\n\n{UYARI[kanal]}\n\n{hash_} #shorts"
    baslik = (m.get("baslik") or bilgi.get("baslik", "")).replace("#shorts", "").replace("#Shorts", "").strip()
    ilk = m.get("ig_ilk_satir") or f"{baslik} 👇"
    # Instagram en fazla 2200 karakter: paragraf sonunda keserek sigdir
    son_kisim = f"\n\n{IG_CAGRI[kanal]}\n\n{UYARI[kanal]}\n\n{hash_}"
    yer = 2150 - len(ilk) - len(son_kisim) - 2
    parcalar, toplam = [], 0
    for p in [x for x in uzun.split("\n\n") if x.strip()]:
        if toplam + len(p) + 2 > yer:
            break
        parcalar.append(p)
        toplam += len(p) + 2
    ig = f"{ilk}\n\n" + "\n\n".join(parcalar) + son_kisim
    return yt[:4950], ig[:2190]


def yukle(video_adi, yayin=None):
    from googleapiclient.http import MediaFileUpload

    video_yolu = os.path.join(KLASOR, "videolar", video_adi)
    bilgi_yolu = os.path.splitext(video_yolu)[0] + ".json"
    with open(bilgi_yolu, encoding="utf-8") as f:
        bilgi = json.load(f)
    kanal = bilgi["kanal"]
    if not os.path.exists(token_yolu(kanal)):
        mesaj(f"HATA: {kanal} kanalina henuz izin verilmedi.")
        return
    yt = servis(kanal)
    m = _metin(kanal, video_adi)
    if m.get("baslik"):
        bilgi["baslik"] = m["baslik"] if "#shorts" in m["baslik"].lower() else m["baslik"] + " #shorts"
    yt_aciklama, _ = aciklamalar(kanal, video_adi, bilgi)
    govde = {
        "snippet": {
            "title": bilgi["baslik"][:100],
            "description": yt_aciklama,
            "tags": bilgi["etiketler"][:15],
            "categoryId": "27",  # Egitim
            "defaultLanguage": bilgi["dil"],
            "defaultAudioLanguage": bilgi["dil"],
        },
        "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False},
    }
    if yayin:  # ornek: "2026-10-13T18:00:00+03:00" -> o saatte otomatik yayin
        govde["status"]["publishAt"] = yayin
    else:  # yayin saati gecmisse hemen herkese acik
        govde["status"]["privacyStatus"] = "public"
    medya = MediaFileUpload(video_yolu, mimetype="video/mp4", chunksize=4 * 1024 * 1024, resumable=True)
    istek = yt.videos().insert(part="snippet,status", body=govde, media_body=medya)
    cevap = None
    while cevap is None:
        durum, cevap = istek.next_chunk()
        if durum:
            mesaj(f"   yukleniyor %{int(durum.progress() * 100)}")
    vid = cevap["id"]
    kapak = os.path.splitext(video_yolu)[0] + "_kapak.jpg"
    if os.path.exists(kapak):
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(kapak, mimetype="image/jpeg")).execute()
            mesaj("   KAPAK yuklendi")
        except Exception as e:
            mesaj(f"KAPAK: YouTube kapagi yuklenemedi: {str(e)[:250]}")
    try:
        oynatma_listesine_ekle(yt, kanal, video_adi, vid)
    except Exception as e:
        mesaj(f"   oynatma listesi eklenemedi: {str(e)[:150]}")
    kayit = os.path.join(KLASOR, "yuklenenler.json")
    try:
        with open(kayit, encoding="utf-8") as f:
            liste = json.load(f)
    except Exception:
        liste = []
    liste.append({"video": video_adi, "youtube_id": vid, "kanal": kanal,
                  "zaman": time.strftime("%Y-%m-%d %H:%M"), "durum": "gizli"})
    with open(kayit, "w", encoding="utf-8") as f:
        json.dump(liste, f, ensure_ascii=False, indent=2)
    durum = cevap.get("status", {})
    mesaj(f"YUKLENDI: https://youtu.be/{vid} | durum: {durum.get('privacyStatus')} | planli yayin: {durum.get('publishAt', 'yok')}")
    mesaj("YouTube Studio'da kontrol edip 'Herkese acik' yapabilirsin.")


LISTE_ADLARI = {
    ("finans", "B"): ("Gelir Kapısı", "Ayda 30.000 TL ve üstü ek gelir yolları. Her biri gerçek bir yöntem ve 3 net adım."),
    ("finans", "A"): ("Para Dersi", "Zenginlerin düşünme şekli, birikim ve paranın kuralları. 1 dakikada bir ders."),
    ("finans", "C"): ("Piyasa Okulu", "Bitcoin, borsa, Nasdaq, altın ve dolar: ne oluyor, neden oluyor? Eğitim amaçlıdır."),
    ("money", "B"): ("Income Unlocked", "Real ways to make an extra $5K+ a month. One method, three clear steps."),
    ("money", "A"): ("Money Lessons", "How the rich think, save and avoid mistakes. One lesson in under a minute."),
    ("money", "C"): ("Market School", "Bitcoin, stocks, the Fed and gold: what's happening and why. Educational only."),
}


def oynatma_listesine_ekle(yt, kanal, video_adi, vid):
    """Videoyu serisinin oynatma listesine ekler (liste yoksa acar)."""
    mid = os.path.splitext(video_adi)[0].split("_", 1)[1]
    with open(os.path.join(KLASOR, "metinler.json"), encoding="utf-8") as f:
        seri = next((m.get("seri", "A") for m in json.load(f) if m.get("kanal") == kanal and m.get("id") == mid), "A")
    if (kanal, seri) not in LISTE_ADLARI:
        return
    yol = os.path.join(KLASOR, "oynatma_listeleri.json")
    try:
        with open(yol, encoding="utf-8") as f:
            listeler = json.load(f)
    except Exception:
        listeler = {}
    anahtar = f"{kanal}_{seri}"
    if anahtar not in listeler:
        ad, aciklama = LISTE_ADLARI[(kanal, seri)]
        r = yt.playlists().insert(part="snippet,status", body={
            "snippet": {"title": ad, "description": aciklama},
            "status": {"privacyStatus": "public"}}).execute()
        listeler[anahtar] = r["id"]
        with open(yol, "w", encoding="utf-8") as f:
            json.dump(listeler, f, indent=2)
        mesaj(f"   yeni oynatma listesi acildi: {ad}")
    yt.playlistItems().insert(part="snippet", body={"snippet": {
        "playlistId": listeler[anahtar], "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute()
    mesaj(f"   oynatma listesine eklendi ({anahtar})")


KANAL_ACIKLAMA = {
    "finans": ("Her gün 1 dakikada para. 💰\n\n"
               "🚪 Gelir Kapısı: Ayda 30.000 TL ve üstü ek gelir yolları\n"
               "📘 Para Dersi: Zenginler nasıl düşünür, nasıl biriktirir\n"
               "📈 Piyasa Okulu: Bitcoin, borsa, altın, dolar — ne oluyor, neden oluyor\n\n"
               "Her gün 18:00'de yeni video. Abone ol, hiçbirini kaçırma.\n"
               "Eğitim amaçlıdır, yatırım tavsiyesi değildir.",
               "para finans \"ek gelir\" \"finansal özgürlük\" bitcoin borsa altın \"gelir kapısı\" \"piyasa okulu\""),
    "money": ("Money explained in under a minute, every day. 💰\n\n"
              "🚪 Income Unlocked: real ways to make an extra $5K+ a month\n"
              "📘 Money Lessons: how the rich think, save and win\n"
              "📈 Market School: Bitcoin, stocks, the Fed — what's happening and why\n\n"
              "New video every day. Subscribe so you don't miss one.\n"
              "Educational only, not financial advice.",
              "money finance \"side hustle\" \"financial freedom\" bitcoin stocks investing \"income unlocked\""),
}


def gizle(video_adi):
    """Yayinlanmis bir YouTube videosunu gizli yapar (silmez; istenirse geri acilabilir)."""
    with open(os.path.join(KLASOR, "yuklenenler.json"), encoding="utf-8") as f:
        kayit = next(x for x in json.load(f) if x.get("video") == video_adi and x.get("youtube_id"))
    yt = servis(kayit["kanal"])
    v = yt.videos().list(part="status", id=kayit["youtube_id"]).execute()["items"][0]
    durum = v["status"]
    durum["privacyStatus"] = "private"
    durum.pop("publishAt", None)
    yt.videos().update(part="status", body={"id": kayit["youtube_id"], "status": durum}).execute()
    mesaj(f"KANAL: {video_adi} YouTube'da gizlendi ({kayit['youtube_id']})")


def aciklama_guncelle(video_adi):
    """Yayinlanmis videonun YouTube basligini ve aciklamasini yeni formule gore gunceller."""
    with open(os.path.join(KLASOR, "yuklenenler.json"), encoding="utf-8") as f:
        kayit = next(x for x in json.load(f) if x.get("video") == video_adi and x.get("youtube_id"))
    kanal = kayit["kanal"]
    yt = servis(kanal)
    v = yt.videos().list(part="snippet", id=kayit["youtube_id"]).execute()["items"][0]
    sn = v["snippet"]
    m = _metin(kanal, video_adi)
    if m.get("baslik"):
        sn["title"] = (m["baslik"] if "#shorts" in m["baslik"].lower() else m["baslik"] + " #shorts")[:100]
    sn["description"], _ = aciklamalar(kanal, video_adi, {"etiketler": sn.get("tags", [])})
    yt.videos().update(part="snippet", body={"id": kayit["youtube_id"], "snippet": {
        k: sn[k] for k in ("title", "description", "categoryId", "tags", "defaultLanguage") if k in sn}}).execute()
    mesaj(f"KANAL: {video_adi} basligi ve aciklamasi guncellendi")


def kanal_guncelle(kanal):
    yt = servis(kanal)
    k = yt.channels().list(part="brandingSettings", mine=True).execute()["items"][0]
    b = k.get("brandingSettings", {})
    b.setdefault("channel", {})
    b["channel"]["description"], b["channel"]["keywords"] = KANAL_ACIKLAMA[kanal]
    yt.channels().update(part="brandingSettings", body={"id": k["id"], "brandingSettings": b}).execute()
    mesaj(f"KANAL aciklamasi guncellendi ({kanal})")


def _sure_sn(iso):
    import re
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    h, mi, se = (int(x) if x else 0 for x in m.groups())
    return h * 3600 + mi * 60 + se


def analiz(kanal="money"):
    """En cok izlenen finans Shorts'larini inceler: saat, gun, sure, baslik."""
    import datetime
    import statistics
    yt = servis(kanal)
    ayarlar = {
        "en": {"bolge": "US", "dil": "en", "saat_farki": -4,
               "aramalar": ["finance #shorts", "money tips #shorts", "investing #shorts", "economy explained #shorts",
                            "gold price #shorts", "personal finance #shorts"]},
        "tr": {"bolge": "TR", "dil": "tr", "saat_farki": 3,
               "aramalar": ["finans #shorts", "ekonomi #shorts", "borsa #shorts", "altın yatırım #shorts",
                            "para biriktirme #shorts", "dolar kuru #shorts"]},
    }
    rapor = {}
    once = (datetime.datetime.utcnow() - datetime.timedelta(days=90)).strftime("%Y-%m-%dT%H:%M:%SZ")
    for dil, a in ayarlar.items():
        idler = []
        for q in a["aramalar"]:
            c = yt.search().list(part="id", q=q, type="video", videoDuration="short", order="viewCount",
                                 publishedAfter=once, regionCode=a["bolge"], relevanceLanguage=a["dil"],
                                 maxResults=50).execute()
            idler += [x["id"]["videoId"] for x in c.get("items", [])]
        idler = list(dict.fromkeys(idler))
        videolar = []
        for i in range(0, len(idler), 50):
            c = yt.videos().list(part="snippet,statistics,contentDetails", id=",".join(idler[i:i + 50])).execute()
            for v in c.get("items", []):
                sure = _sure_sn(v["contentDetails"].get("duration"))
                if not 5 <= sure <= 180:
                    continue
                zaman = datetime.datetime.strptime(v["snippet"]["publishedAt"], "%Y-%m-%dT%H:%M:%SZ")
                yerel = zaman + datetime.timedelta(hours=a["saat_farki"])
                videolar.append({
                    "baslik": v["snippet"]["title"], "kanal": v["snippet"]["channelTitle"],
                    "izlenme": int(v["statistics"].get("viewCount", 0)),
                    "begeni": int(v["statistics"].get("likeCount", 0)),
                    "sure": sure, "saat_yerel": yerel.hour, "gun": yerel.strftime("%A"),
                    "saat_tr": (zaman + datetime.timedelta(hours=3)).hour,
                })
        videolar.sort(key=lambda x: -x["izlenme"])
        ust = videolar[:100]

        def dagilim(anahtar):
            d = {}
            for v in ust:
                d[v[anahtar]] = d.get(v[anahtar], 0) + 1
            return dict(sorted(d.items(), key=lambda kv: -kv[1]))
        rapor[dil] = {
            "video_sayisi": len(videolar),
            "ust100_ortalama_sure": round(statistics.mean(v["sure"] for v in ust), 1) if ust else None,
            "ust100_medyan_sure": statistics.median(v["sure"] for v in ust) if ust else None,
            "yayin_saati_yerel": dagilim("saat_yerel"),
            "yayin_saati_turkiye": dagilim("saat_tr"),
            "gun": dagilim("gun"),
            "ust_kanallar": dict(list({}.items())),
            "ilk40": ust[:40],
        }
        kanallar = {}
        for v in ust:
            kanallar[v["kanal"]] = kanallar.get(v["kanal"], 0) + v["izlenme"]
        rapor[dil]["ust_kanallar"] = dict(sorted(kanallar.items(), key=lambda kv: -kv[1])[:15])
        mesaj(f"{dil}: {len(videolar)} video incelendi")
    with open(os.path.join(KLASOR, "analiz_raporu.json"), "w", encoding="utf-8") as f:
        json.dump(rapor, f, ensure_ascii=False, indent=1)
    mesaj("Analiz bitti: analiz_raporu.json")


def kanal_analizi(kanal="money"):
    """Gercek finans kanallarini bulup son Shorts'larini inceler."""
    import datetime
    import statistics
    yt = servis(kanal)
    ayarlar = {
        "en": {"ulkeler": {"US", "GB", "CA", "AU"}, "saat_farki": -4, "dil": "en",
               "aramalar": ["personal finance shorts", "money explained", "investing for beginners",
                            "finance facts", "economy explained", "stock market shorts", "money tips"]},
        "tr": {"ulkeler": {"TR"}, "saat_farki": 3, "dil": "tr",
               "aramalar": ["finans", "ekonomi", "borsa", "yatırım", "para", "altın yatırım", "kişisel finans"]},
    }
    rapor = {}
    for dil, a in ayarlar.items():
        kanal_idler = []
        for q in a["aramalar"]:
            c = yt.search().list(part="snippet", q=q, type="channel", order="relevance",
                                 relevanceLanguage=a["dil"], maxResults=50).execute()
            kanal_idler += [x["snippet"]["channelId"] for x in c.get("items", [])]
        kanal_idler = list(dict.fromkeys(kanal_idler))
        kanallar = []
        for i in range(0, len(kanal_idler), 50):
            c = yt.channels().list(part="snippet,statistics,contentDetails", id=",".join(kanal_idler[i:i + 50])).execute()
            for k in c.get("items", []):
                abone = int(k["statistics"].get("subscriberCount", 0) or 0)
                ulke = k["snippet"].get("country")
                if abone >= 50000 and (ulke in a["ulkeler"] or (ulke is None and dil == "tr" and False)):
                    kanallar.append({"ad": k["snippet"]["title"], "abone": abone, "ulke": ulke,
                                     "yuklemeler": k["contentDetails"]["relatedPlaylists"]["uploads"]})
        sonuc = []
        for k in kanallar[:40]:
            try:
                p = yt.playlistItems().list(part="contentDetails", playlistId=k["yuklemeler"], maxResults=50).execute()
            except Exception:
                continue
            vid = [x["contentDetails"]["videoId"] for x in p.get("items", [])]
            if not vid:
                continue
            v = yt.videos().list(part="snippet,statistics,contentDetails", id=",".join(vid)).execute()
            shorts = []
            for x in v.get("items", []):
                sure = _sure_sn(x["contentDetails"].get("duration"))
                if sure <= 90:
                    z = datetime.datetime.strptime(x["snippet"]["publishedAt"], "%Y-%m-%dT%H:%M:%SZ")
                    shorts.append({"baslik": x["snippet"]["title"], "izlenme": int(x["statistics"].get("viewCount", 0)),
                                   "sure": sure, "zaman": z.isoformat(),
                                   "saat_yerel": (z + datetime.timedelta(hours=a["saat_farki"])).hour,
                                   "saat_tr": (z + datetime.timedelta(hours=3)).hour,
                                   "gun": z.strftime("%A")})
            if len(shorts) < 8:
                continue  # Shorts agirlikli olmayan kanallari atla
            zamanlar = sorted(datetime.datetime.fromisoformat(s["zaman"]) for s in shorts)
            gun_araligi = max(1, (zamanlar[-1] - zamanlar[0]).days)
            sonuc.append({"kanal": k["ad"], "abone": k["abone"], "ulke": k["ulke"],
                          "shorts_sayisi": len(shorts),
                          "gunde_shorts": round(len(shorts) / gun_araligi, 2),
                          "medyan_izlenme": statistics.median(s["izlenme"] for s in shorts),
                          "medyan_sure": statistics.median(s["sure"] for s in shorts),
                          "saatler_tr": sorted(s["saat_tr"] for s in shorts),
                          "en_iyi5": sorted(shorts, key=lambda s: -s["izlenme"])[:5]})
        sonuc.sort(key=lambda r: -r["medyan_izlenme"])
        rapor[dil] = sonuc
        mesaj(f"{dil}: {len(kanallar)} buyuk kanal, {len(sonuc)} tanesi Shorts agirlikli")
    with open(os.path.join(KLASOR, "kanal_analizi.json"), "w", encoding="utf-8") as f:
        json.dump(rapor, f, ensure_ascii=False, indent=1)
    mesaj("Kanal analizi bitti: kanal_analizi.json")


def ig_kaydet(kanal):
    """Panodaki Instagram anahtarini (token) dosyaya yazar; anahtar ekrana basilmaz."""
    import subprocess
    import requests
    metin = subprocess.run(["powershell", "-NoProfile", "-Command", "Get-Clipboard"],
                           capture_output=True, text=True).stdout.strip()
    if not metin.startswith("IG") or len(metin) < 50:
        mesaj("HATA: Panoda Instagram anahtari yok. Once 'Copy' dugmesine basilmali.")
        return
    try:
        r = requests.get("https://graph.instagram.com/v21.0/me",
                         params={"fields": "user_id,username", "access_token": metin}, timeout=30)
        bilgi = r.json()
    except Exception as e:
        mesaj(f"HATA: Instagram'a ulasilamadi: {e}")
        return
    if "username" not in bilgi:
        mesaj("HATA: Anahtar calismadi: " + str(bilgi.get("error", {}).get("message", "")))
        return
    with open(os.path.join(KLASOR, f"instagram_{kanal}.json"), "w", encoding="utf-8") as f:
        json.dump({"token": metin, "user_id": bilgi.get("user_id"), "kullanici": bilgi["username"],
                   "kayit": time.strftime("%Y-%m-%d")}, f)
    subprocess.run(["powershell", "-NoProfile", "-Command", "Set-Clipboard -Value ' '"])
    mesaj(f"Instagram baglandi ({kanal}): @{bilgi['username']}")


IG_API = "https://graph.instagram.com/v21.0"


def ig_hazirla(video_yolu):
    """Videoyu Instagram Reels'in istedigi bicime cevirir (H.264, AAC 48kHz, faststart)."""
    import subprocess
    import imageio_ffmpeg
    cikis = os.path.join(KLASOR, "gecici", "ig_" + os.path.basename(video_yolu))
    os.makedirs(os.path.dirname(cikis), exist_ok=True)
    komut = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-i", video_yolu,
             "-c:v", "libx264", "-profile:v", "main", "-level", "4.0", "-pix_fmt", "yuv420p", "-r", "30",
             "-g", "60", "-keyint_min", "60", "-sc_threshold", "0", "-color_range", "tv",
             "-b:v", "6M", "-maxrate", "8M", "-bufsize", "12M",
             "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1",
             "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "128k",
             "-movflags", "+faststart", cikis]
    r = subprocess.run(komut, capture_output=True, text=True)
    if r.returncode != 0:
        mesaj("   cevirme hatasi: " + r.stderr[-300:])
        return video_yolu
    try:
        bilgi = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-i", cikis], capture_output=True,
                               text=True).stderr
        mesaj("   video bilgisi: " + " | ".join(l.strip() for l in bilgi.splitlines()
                                                  if "Stream" in l or "Duration" in l)[:400])
        if "Video:" not in bilgi:
            mesaj("HATA: Instagram icin hazirlanan dosyada goruntu yok, orijinal video kullaniliyor")
            return video_yolu
    except Exception:
        pass
    return cikis


def _link_calisiyor(link):
    """Linkin gercekten videoyu verdigini kontrol eder."""
    import requests
    try:
        r = requests.get(link, headers={"Range": "bytes=0-1023"}, timeout=30, stream=True)
        tur = r.headers.get("Content-Type", "")
        r.close()
        return r.status_code in (200, 206) and ("video" in tur or "octet" in tur or "image" in tur)
    except Exception:
        return False


def gecici_linkler(video_yolu):
    """Videoyu sirayla farkli gecici sitelere koyar; her calisan linki verir (Instagram oradan alir)."""
    import requests
    ad = os.path.basename(video_yolu)
    tur = "image/jpeg" if ad.lower().endswith((".jpg", ".jpeg")) else "video/mp4"
    UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

    def uguu(f):
        return requests.post("https://uguu.se/upload", files={"files[]": (ad, f, tur)},
                             timeout=300, headers=UA).json()["files"][0]["url"]

    def litterbox(f):
        return requests.post("https://litterbox.catbox.moe/resources/internals/api.php",
                             data={"reqtype": "fileupload", "time": "12h"},
                             files={"fileToUpload": (ad, f, tur)}, timeout=300, headers=UA).text.strip()

    def catbox(f):
        return requests.post("https://catbox.moe/user/api.php", data={"reqtype": "fileupload"},
                             files={"fileToUpload": (ad, f, tur)}, timeout=300, headers=UA).text.strip()

    def sifirx(f):
        return requests.post("https://0x0.st", data={"expires": "6"}, files={"file": (ad, f, tur)},
                             timeout=300, headers={"User-Agent": "mgo-robot/1.0"}).text.strip()

    def x0(f):
        return requests.post("https://x0.at", files={"file": (ad, f, tur)}, timeout=300,
                             headers={"User-Agent": "curl/8.5.0"}).text.strip()

    def envs(f):
        return requests.post("https://envs.sh", files={"file": (ad, f, tur)}, timeout=300,
                             headers={"User-Agent": "curl/8.5.0"}).text.strip()

    def pomf(f):
        return requests.post("https://pomf2.lain.la/upload.php", files={"files[]": (ad, f, tur)},
                             timeout=300, headers=UA).json()["files"][0]["url"]

    def tmpfiles(f):
        u = requests.post("https://tmpfiles.org/api/v1/upload",
                          files={"file": (ad, f, tur)}, timeout=300).json()["data"]["url"]
        return u.replace("tmpfiles.org/", "tmpfiles.org/dl/", 1).replace("http://", "https://")

    for isim, fn in (("uguu", uguu), ("x0", x0), ("envs", envs), ("pomf", pomf), ("litterbox", litterbox),
                     ("catbox", catbox), ("tmpfiles", tmpfiles)):
        try:
            with open(video_yolu, "rb") as f:
                link = fn(f)
        except Exception as e:
            mesaj(f"   gecici site {isim} olmadi: {str(e)[:100]}")
            continue
        if not link.startswith("https://"):
            mesaj(f"   gecici site {isim} cevabi: {link[:100]}")
            continue
        if not _link_calisiyor(link):
            mesaj(f"   gecici site {isim} linki acilmiyor")
            continue
        mesaj(f"   gecici link hazir ({isim})")
        yield link


def gecici_link(video_yolu):
    return next(gecici_linkler(video_yolu), None)


def ig_yukle(video_adi, kanal=None, kuru=False):
    """Videoyu Instagram'a Reels olarak yukler (gecici link uzerinden, 5 yedek site)."""
    import requests
    video_yolu = os.path.join(KLASOR, "videolar", video_adi)
    with open(os.path.splitext(video_yolu)[0] + ".json", encoding="utf-8") as f:
        bilgi = json.load(f)
    kanal = kanal or bilgi["kanal"]
    with open(os.path.join(KLASOR, f"instagram_{kanal}.json"), encoding="utf-8") as f:
        ig = json.load(f)
    token, uid = ig["token"], ig["user_id"]
    _, yazi = aciklamalar(kanal, video_adi, bilgi)
    mesaj(f"Instagram (@{ig['kullanici']}) icin hazirlaniyor...")
    hazir = ig_hazirla(video_yolu)
    kapak_link = None
    kapak = os.path.splitext(video_yolu)[0] + "_kapak.jpg"
    if os.path.exists(kapak):
        kapak_link = next(gecici_linkler(kapak), None)
    def kutu_dene(veri):
        r = requests.post(f"{IG_API}/{uid}/media", data=veri, timeout=60).json()
        if "id" not in r:
            mesaj("   Instagram kutu acmadi: " + json.dumps(r.get("error", r), ensure_ascii=False)[:200])
            return None
        mesaj("   video gonderildi, Instagram isliyor...")
        d = {}
        for _ in range(60):
            time.sleep(10)
            d = requests.get(f"{IG_API}/{r['id']}", params={"fields": "status_code,status",
                                                           "access_token": token}, timeout=30).json()
            if d.get("status_code") in ("FINISHED", "ERROR", "EXPIRED"):
                break
        if d.get("status_code") == "FINISHED":
            return r["id"]
        mesaj("   Instagram isleyemedi: " + json.dumps(d, ensure_ascii=False)[:200])
        return None

    kutu = None
    # 2) Olmazsa gecici link ile
    for adres in ([] if kutu else gecici_linkler(hazir)):
        veri = {"media_type": "REELS", "video_url": adres, "caption": yazi,
                "share_to_feed": "true", "access_token": token}
        denemeler = ([dict(veri, cover_url=kapak_link)] if kapak_link else []) + [veri]
        for i, v in enumerate(denemeler):
            kutu = kutu_dene(v)
            if kutu:
                break
            if kapak_link and i == 0:
                mesaj("   KAPAK ile olmadi, ayni video kapaksiz deneniyor")
        if kutu:
            break
        mesaj("   siradaki gecici site deneniyor")
    if not kutu:
        mesaj("HATA: Instagram hicbir gecici siteden videoyu alamadi.")
        return
    if kuru:
        mesaj("INSTAGRAM KURU TEST TAMAM: video ve kapak hazir, yayinlanmadi")
        return
    p = {}
    for _ in range(4):
        p = requests.post(f"{IG_API}/{uid}/media_publish", data={
            "creation_id": kutu, "access_token": token}, timeout=60).json()
        if "id" in p:
            break
        time.sleep(15)
    if "id" not in p:
        mesaj("HATA (yayin): " + json.dumps(p.get("error", p), ensure_ascii=False))
        return
    link = requests.get(f"{IG_API}/{p['id']}", params={"fields": "permalink",
                                                       "access_token": token}, timeout=30).json()
    kayit = os.path.join(KLASOR, "yuklenenler.json")
    try:
        with open(kayit, encoding="utf-8") as f:
            liste = json.load(f)
    except Exception:
        liste = []
    liste.append({"video": video_adi, "instagram_id": p["id"], "kanal": kanal,
                  "zaman": time.strftime("%Y-%m-%d %H:%M"), "link": link.get("permalink", "")})
    with open(kayit, "w", encoding="utf-8") as f:
        json.dump(liste, f, ensure_ascii=False, indent=2)
    mesaj(f"INSTAGRAM'DA YAYINDA: {link.get('permalink', p['id'])}")


def gorevi_calistir():
    yol = os.path.join(KLASOR, "youtube_gorevi.json")
    with open(yol, encoding="utf-8") as f:
        gorev = json.load(f)
    os.remove(yol)
    if gorev["islem"] == "coklu":
        for adim in gorev["adimlar"]:
            if adim.get("islem") == "bekle":
                time.sleep(adim.get("saniye", 60)); continue
            islem_yap(adim)
    else:
        islem_yap(gorev)


def islem_yap(gorev):
    if gorev["islem"] == "baglan":
        baglan(gorev["kanal"])
    elif gorev["islem"] == "yt_sifrele":
        import yt_kasa
        yt_kasa.sifrele()
    elif gorev["islem"] == "kanal_analizi":
        kanal_analizi(gorev.get("kanal", "money"))
    elif gorev["islem"] == "analiz":
        analiz(gorev.get("kanal", "money"))
    elif gorev["islem"] == "github_kur":
        import github_kur
        github_kur.main()
    elif gorev["islem"] == "gh_gonder":
        import github_kur
        github_kur.dosya_gonder(gorev["dosyalar"])
    elif gorev["islem"] == "gh_calistir":
        import github_kur
        github_kur.calistir(gorev.get("girdiler", {}))
    elif gorev["islem"] == "gh_indir":
        import github_kur
        github_kur.video_indir()
    elif gorev["islem"] == "gh_durum":
        import github_kur
        github_kur.durum()
    elif gorev["islem"] == "ig_yukle":
        ig_yukle(gorev["video"], gorev.get("kanal"))
    elif gorev["islem"] == "ig_kaydet":
        ig_kaydet(gorev["kanal"])
    elif gorev["islem"] == "yukle":
        yukle(gorev["video"], gorev.get("yayin"))
    else:
        mesaj("Bilinmeyen islem: " + str(gorev))
