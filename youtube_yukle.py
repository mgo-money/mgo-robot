# MGO YouTube yukleyici
# youtube_gorevi.json ile calisir:
#   {"islem": "baglan", "kanal": "finans"}               -> kanala bir kerelik izin
#   {"islem": "yukle", "video": "finans_003.mp4"}        -> videoyu GIZLI olarak yukler
# Videolar her zaman "gizli" yuklenir; yayinlamak sahibinin onayina kalir.

import json
import os
import time
import sys

KLASOR = os.path.dirname(os.path.abspath(__file__))
SIR_DOSYASI = os.path.join(KLASOR, "client_secret.json")
KAPSAM = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube.readonly"]
# Yeni izinde istenenler: video yonetimi (baslik/gorunurluk) + izlenme analizi (izleyici ne zaman kaydirdi)
KAPSAM_YENI = KAPSAM + ["https://www.googleapis.com/auth/youtube",
                        "https://www.googleapis.com/auth/youtube.force-ssl",
                        "https://www.googleapis.com/auth/yt-analytics.readonly"]


def mesaj(yazi):
    onemli = any(k in yazi for k in ("HATA", "YUKLENDI", "KAPAK", "dogrudan", "KANAL"))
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
UYARI = {"finans": "Eğitim amaçlıdır.", "money": "Educational only, not financial advice."}


def _metin(kanal, video_adi):
    mid = os.path.splitext(video_adi)[0].split("_", 1)[1]
    try:
        with open(os.path.join(KLASOR, "metinler.json"), encoding="utf-8") as f:
            return next((m for m in json.load(f) if m.get("kanal") == kanal and m.get("id") == mid), {})
    except Exception:
        return {}


def aciklamalar(kanal, video_adi, bilgi):
    """YouTube aciklamasi: konunun uzun ve ilgi cekici anlatimi + cagri + etiketler."""
    m = _metin(kanal, video_adi)
    uzun = (m.get("uzun_aciklama") or m.get("aciklama") or " ".join(
        s.get("konusma", "") for s in m.get("sahneler", [])[:-1])).strip()
    etiketler = list(dict.fromkeys((m.get("etiketler") or []) + (bilgi.get("etiketler") or [])))[:6]
    hash_ = " ".join("#" + e.replace(" ", "").replace("-", "") for e in etiketler)
    kay = m.get("kaynaklar") or []
    kay_yazi = ("Kaynaklar: " + "; ".join(kay) + "\n\n") if kay else ""   # kaynaklar videoda degil, sadece aciklamada
    return f"{uzun}\n\n{kay_yazi}{CAGRI[kanal]}\n\n{UYARI[kanal]}\n\n{hash_} #shorts"[:4950]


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
    yt_aciklama = aciklamalar(kanal, video_adi, bilgi)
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
    # Gercekci yapay zeka gorseli olan videolarda YouTube'un "degistirilmis/sentetik icerik" kutusu isaretlenir
    if m.get("yapay_icerik"):
        govde["status"]["containsSyntheticMedia"] = True
    cevap = None
    for deneme in range(2):
        medya = MediaFileUpload(video_yolu, mimetype="video/mp4", chunksize=4 * 1024 * 1024, resumable=True)
        istek = yt.videos().insert(part="snippet,status", body=govde, media_body=medya)
        try:
            while cevap is None:
                durum, cevap = istek.next_chunk()
                if durum:
                    mesaj(f"   yukleniyor %{int(durum.progress() * 100)}")
            break
        except Exception as e:
            # Etiket alani reddedilirse video etiketsiz de olsa yayina cik (yayin saati kacmasin)
            if deneme == 0 and "containsSyntheticMedia" in govde["status"]:
                mesaj(f"Not: yapay icerik etiketi reddedildi ({str(e)[:150]}), etiketsiz yukleniyor.")
                del govde["status"]["containsSyntheticMedia"]
                cevap = None
                continue
            raise
    vid = cevap["id"]
    kapak = os.path.splitext(video_yolu)[0] + "_kapak.jpg"
    if os.path.exists(kapak):
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(kapak, mimetype="image/jpeg")).execute()
            mesaj("   KAPAK yuklendi")
        except Exception as e:
            mesaj(f"KAPAK: YouTube kapagi yuklenemedi: {str(e)[:250]}")
    # Videonun altina konuyla ilgili bir soru yorumu yaz (videonun icinde soru yok; sabitleme elle yapilir)
    if m.get("yorum"):
        try:
            yt.commentThreads().insert(part="snippet", body={"snippet": {
                "videoId": vid,
                "topLevelComment": {"snippet": {"textOriginal": m["yorum"]}}}}).execute()
            mesaj("   YORUM yazildi (Studio'dan sabitleyebilirsin)")
        except Exception as e:
            mesaj(f"YORUM: yazilamadi (video yine yayinda): {str(e)[:250]}")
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


KANAL_ACIKLAMA = {
    "finans": ("Paranın mantığını anlamak istiyorsan doğru yerdesin.\n\n"
               "Ekonomik özgürlük yolunda ilk adım, paranın nasıl çalıştığını bilmektir. "
               "Bankalar parayı nasıl kazanır, enflasyon cebini nasıl etkiler, zenginler parayı nasıl düşünür? "
               "Hepsinin cevabı burada.\n\n"
               "Her gün kısa bir hikâyeyle, gerçek örneklerle ve sonunda \"aa, cidden mi?\" diyeceğin bir bilgiyle karşındayız.\n\n"
               "Para hakkında merak ettiğin ne varsa, burada bulursun. Her gün yeni bir video seni bekliyor.",
               "para finans enflasyon borsa altın dolar bitcoin ekonomi \"para yönetimi\" \"ekonomik özgürlük\""),
    "money": ("If you want to understand how money really works, you're in the right place.\n\n"
              "The road to financial freedom starts with knowing how money works. "
              "How do banks make their profit? How does inflation quietly shrink your savings? "
              "How do the wealthy think differently? You'll find the answers here.\n\n"
              "Every day, one short story, real examples, and an ending that makes you say \"wait, really?\"\n\n"
              "Whatever you've been curious about when it comes to money, you'll find it here. "
              "A new video is waiting for you every day.",
              "money finance investing economics business billionaires inflation gold bitcoin stocks \"financial freedom\""),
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


def kapak_degistir(video_adi, kapak_yolu):
    """Yayindaki/planli bir videonun YouTube kapagini yeni kapakla degistirir."""
    from googleapiclient.http import MediaFileUpload
    with open(os.path.join(KLASOR, "yuklenenler.json"), encoding="utf-8") as f:
        kayit = next(x for x in json.load(f) if x.get("video") == video_adi and x.get("youtube_id"))
    yt = servis(kayit["kanal"])
    yt.thumbnails().set(videoId=kayit["youtube_id"], media_body=MediaFileUpload(kapak_yolu, mimetype="image/jpeg")).execute()
    mesaj(f"KAPAK degisti: {video_adi} ({kayit['youtube_id']})")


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
    sn["description"] = aciklamalar(kanal, video_adi, {"etiketler": sn.get("tags", [])})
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
    elif gorev["islem"] == "yukle":
        yukle(gorev["video"], gorev.get("yayin"))
    else:
        mesaj("Bilinmeyen islem: " + str(gorev))


def listeleri_sil(kanal):
    """Robotun actigi eski seri oynatma listelerini siler (videolar SILINMEZ). Listenin kimligi ya da adi seri adiyla eslesirse."""
    yt = servis(kanal)
    kayitli = set()
    try:
        with open(os.path.join(KLASOR, "oynatma_listeleri.json"), encoding="utf-8") as f:
            kayitli = {v for k, v in json.load(f).items() if k.startswith(kanal)}
    except Exception:
        pass
    seri = ("gelir kap", "income unlocked", "para dersi", "money lesson", "piyasa okulu", "market school")
    cevap = yt.playlists().list(part="snippet", mine=True, maxResults=50).execute()
    satirlar = []
    for p in cevap.get("items", []):
        ad = p["snippet"]["title"]
        satirlar.append(ad)
        if p["id"] in kayitli or any(x in ad.lower() for x in seri):
            yt.playlists().delete(id=p["id"]).execute()
            mesaj(f"LISTE SILINDI ({kanal}): {ad}")
        else:
            mesaj(f"liste dokunulmadi ({kanal}): {ad}")
    with open(os.path.join(KLASOR, "liste_sonuc.txt"), "a", encoding="utf-8") as f:
        f.write(f"{kanal}: bulunan listeler = {satirlar or 'HIC YOK'}\n")


def yukle_uzun(mp4, bilgi_json, kapak, kanal="finans", yayin=None):
    """Uzun (yatay) video: baslik/aciklama/etiket bilgi_json'dan. yayin = '2026-11-15T20:00:00+03:00' -> planli yayin."""
    from googleapiclient.http import MediaFileUpload
    with open(bilgi_json, encoding="utf-8") as f:
        b = json.load(f)
    try:
        with open(os.path.join(KLASOR, "yuklenenler.json"), encoding="utf-8") as f:
            liste = json.load(f)
    except Exception:
        liste = []
    ad = os.path.basename(mp4)
    if any(x.get("video") == ad for x in liste):
        mesaj(f"{ad} zaten yuklenmis, tekrar yuklenmiyor")
        return
    yt = servis(kanal)
    aciklama = (b["aciklama"] + "\n\n" + CAGRI[kanal] + "\n\n" + UYARI[kanal] + "\n\n"
                + " ".join("#" + e.replace(" ", "") for e in b["etiketler"][:3]))[:4900]
    govde = {"snippet": {"title": b["baslik"][:100], "description": aciklama, "tags": b["etiketler"][:15],
                         "categoryId": "27", "defaultLanguage": "tr", "defaultAudioLanguage": "tr"},
             "status": {"privacyStatus": "private" if yayin else "public", "selfDeclaredMadeForKids": False}}
    if yayin:
        govde["status"]["publishAt"] = yayin
    medya = MediaFileUpload(mp4, mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    istek = yt.videos().insert(part="snippet,status", body=govde, media_body=medya)
    cevap = None
    while cevap is None:
        durum, cevap = istek.next_chunk()
        if durum:
            mesaj(f"   yukleniyor %{int(durum.progress() * 100)}")
    vid = cevap["id"]
    if kapak and os.path.exists(kapak):
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(kapak, mimetype="image/jpeg")).execute()
            mesaj("   KAPAK yuklendi")
        except Exception as e:
            mesaj(f"KAPAK: yuklenemedi: {str(e)[:250]}")
    if b.get("yorum"):
        try:
            yt.commentThreads().insert(part="snippet", body={"snippet": {"videoId": vid, "topLevelComment": {
                "snippet": {"textOriginal": b["yorum"]}}}}).execute()
            mesaj("   YORUM yazildi (sabitleme Mustafa'da)")
        except Exception as e:
            mesaj(f"YORUM: yazilamadi: {str(e)[:250]}")
    liste.append({"video": ad, "youtube_id": vid, "kanal": kanal, "zaman": time.strftime("%Y-%m-%d %H:%M"),
                  "durum": "planli" if yayin else "acik"})
    with open(os.path.join(KLASOR, "yuklenenler.json"), "w", encoding="utf-8") as f:
        json.dump(liste, f, ensure_ascii=False, indent=2)
    mesaj(f"YUKLENDI: https://youtu.be/{vid} | planli yayin: {yayin or 'yok'}")


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "uzun":
    yukle_uzun(sys.argv[2], sys.argv[3], sys.argv[4], yayin=(sys.argv[5] if len(sys.argv) > 5 else None))
