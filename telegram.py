"""Mustafa'ya Telegram bildirimi. Anahtar: TELEGRAM_TOKEN (GitHub gizli kasasi).
Sohbet numarasi ilk "merhaba"dan otomatik bulunur ve telegram_chat.txt'ye yazilir.
Kullanim: python telegram.py test | rapor"""
import datetime as dt
import json
import os
import sys

import requests

KLASOR = os.path.dirname(os.path.abspath(__file__))
CHAT_DOSYA = os.path.join(KLASOR, "telegram_chat.txt")


def not_yaz(yazi):
    print(("::notice::" if os.environ.get("GITHUB_ACTIONS") else "") + ">> " + yazi, flush=True)


def _token():
    return os.environ.get("TELEGRAM_TOKEN", "").strip()


def _chat():
    if os.path.exists(CHAT_DOSYA):
        c = open(CHAT_DOSYA, encoding="utf-8").read().strip()
        if c:
            return c
    t = _token()
    if not t:
        return None
    try:
        r = requests.get(f"https://api.telegram.org/bot{t}/getUpdates", timeout=30).json()
        if not r.get("ok"):
            not_yaz(f"Telegram anahtari kabul edilmedi: {r.get('description')}")
        for u in reversed(r.get("result", [])):
            sohbet = (u.get("message") or {}).get("chat") or {}
            if sohbet.get("type") == "private":
                with open(CHAT_DOSYA, "w", encoding="utf-8") as f:
                    f.write(str(sohbet["id"]))
                return str(sohbet["id"])
    except Exception as e:
        not_yaz(f"Telegram sohbet bulunamadi: {e}")
    return None


def gonder(yazi, foto=None):
    """Hata verirse robotu durdurmaz."""
    t, c = _token(), _chat()
    if not t or not c:
        not_yaz("Telegram ayarli degil: " + ("anahtar yok" if not t else "bota henuz merhaba yazilmamis"))
        return False
    try:
        if foto and os.path.exists(foto):
            with open(foto, "rb") as f:
                r = requests.post(f"https://api.telegram.org/bot{t}/sendPhoto",
                                  data={"chat_id": c, "caption": yazi[:1000]}, files={"photo": f}, timeout=60)
        else:
            r = requests.post(f"https://api.telegram.org/bot{t}/sendMessage",
                              data={"chat_id": c, "text": yazi, "disable_web_page_preview": "true"}, timeout=30)
        return r.ok
    except Exception as e:
        print(f">> Telegram gonderilemedi: {e}")
        return False


def gonder_video(yazi, video, genislik=1080, yukseklik=1920):
    """Hazir videoyu (sesli) Telegram'a yollar. Hata verirse robotu durdurmaz."""
    t, c = _token(), _chat()
    if not t or not c or not video or not os.path.exists(video):
        return False
    if os.path.getsize(video) > 49 * 1024 * 1024:   # Telegram bot siniri 50 MB
        not_yaz("Video Telegram icin cok buyuk, gonderilmedi.")
        return False
    try:
        with open(video, "rb") as f:
            r = requests.post(f"https://api.telegram.org/bot{t}/sendVideo",
                              data={"chat_id": c, "caption": yazi[:1000], "supports_streaming": "true",
                                    "width": genislik, "height": yukseklik},
                              files={"video": f}, timeout=180)
        return r.ok
    except Exception as e:
        print(f">> Telegram video gonderilemedi: {e}")
        return False


def red_mesajlari(tarih):
    """Bugun Mustafa'nin yazdigi 'red', 'red finans', 'red money' mesajlarindan kanal listesi dondurur."""
    import datetime as dt
    t, c = _token(), _chat()
    if not t or not c:
        return []
    r = requests.get(f"https://api.telegram.org/bot{t}/getUpdates", params={"limit": 100}, timeout=30).json()
    tr = dt.timezone(dt.timedelta(hours=3))
    kanallar = set()
    for u in r.get("result", []):
        m = u.get("message") or {}
        if str((m.get("chat") or {}).get("id")) != c or not m.get("text"):
            continue
        if dt.datetime.fromtimestamp(m.get("date", 0), tr).date() != tarih:
            continue
        yazi = m["text"].lower().replace("ı", "i")
        if not (yazi.startswith("red") or "iptal" in yazi):
            continue
        secilen = {k for k in ("finans", "money") if k in yazi}
        kanallar |= secilen or {"finans", "money"}
    return sorted(kanallar)


KANAL_AD = {"money": "MGO Money", "finans": "MGO Finans"}


def rapor():
    """Sabah raporu: her videonun toplam ve son ~24 saatteki izlenmesi."""
    try:
        d = json.load(open(os.path.join(KLASOR, "istatistik.json"), encoding="utf-8"))
        gecmis = json.load(open(os.path.join(KLASOR, "istatistik_gecmis.json"), encoding="utf-8"))
    except Exception:
        return
    simdi = dt.datetime.utcnow()
    # GitHub zamanlayici gorevi saatlerce gecikebiliyor: sabah raporu ogleden sonra/aksam gelmesin (TR 06-12 disinda sessiz gec)
    tr_saat = (simdi + dt.timedelta(hours=3)).hour
    if not (6 <= tr_saat < 12):
        print("sabah raporu atlandi: gec calisti (TR saat %d)" % tr_saat)
        return
    onceki = None
    for g in gecmis[:-1]:
        z = dt.datetime.strptime(g["zaman"], "%Y-%m-%dT%H:%MZ")
        if simdi - z >= dt.timedelta(hours=20):
            onceki = g
    satirlar = ["Günaydın! Dünün rakamları:"]
    for kanal in ("finans",):  # Money durduruldu 2026-10-29
        yt = [v for v in d["videolar"] if v["platform"] == "youtube" and v["kanal"] == kanal]
        toplam = sum(v.get("izlenme", 0) for v in yt)
        artis = ""
        if onceki:
            once = sum((onceki["v"].get(v["id"]) or {}).get("izlenme", 0) for v in yt)
            artis = f" (son 24 saatte +{toplam - once})"
        satirlar.append(f"\n{KANAL_AD[kanal]} YouTube: toplam {toplam} izlenme{artis}, {d.get(kanal + '_abone', '?')} abone")
        if yt:
            son = sorted(yt, key=lambda v: v.get("yayin_saat", v["yayin"]))[-1]
            satirlar.append(f"  Son video: {son['baslik'].replace(' #shorts', '')} – {son.get('izlenme', 0)} izlenme, {son.get('begeni', 0)} beğeni")
    gonder("\n".join(satirlar))


if __name__ == "__main__":
    islem = sys.argv[1] if len(sys.argv) > 1 else "test"
    if islem == "rapor":
        rapor()
    else:
        not_yaz("Telegram test: " + str(gonder("Merhaba Mustafa! MGO Robot bağlandı. Bundan sonra videolar hazır olunca, yayınlanınca ya da bir sorun olursa buradan haber vereceğim.")))
