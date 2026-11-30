"""Uzun video: gunluk.py'nin 13:07 (hazirla) ve 18:00 (yayinla) calismalarina baglanir.
uzun_canli.json: {"id": "kural7", "gun": "2026-12-01", "durum": "bekliyor"}
 - 13:07: Release'teki Telegram kopyasini onizleme olarak yollar.
 - 18:00: 'red finans' yazilmadiysa videoyu YouTube'a yukler ve HEMEN herkese acik yayinlar (planli yukleme yok).
"""
import datetime as dt
import json
import os
import subprocess

TR = dt.timezone(dt.timedelta(hours=3))
DOSYA = "uzun_canli.json"


def _oku():
    try:
        return json.load(open(DOSYA, encoding="utf-8"))
    except Exception:
        return None


def _yaz(d):
    json.dump(d, open(DOSYA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def _bugun():
    return dt.datetime.now(TR).date()


def _indir(id_):
    os.makedirs("uzun_indir", exist_ok=True)
    subprocess.run(["gh", "release", "download", f"uzun-{id_}", "-D", "uzun_indir", "--clobber"], check=True)


def onizleme():
    d = _oku()
    if not d or d.get("gun") != _bugun().isoformat() or d.get("durum") != "bekliyor":
        return
    import telegram
    id_ = d["id"]
    try:
        _indir(id_)
        b = json.load(open(f"uzun_indir/uzun_{id_}_youtube.json", encoding="utf-8"))
        telegram.gonder_video(
            "UZUN VIDEO ONIZLEME: " + b["baslik"] + "\nBugun 18:00'de herkese acik yayinlanir. Duzeltilecek bir sey varsa yaz, "
            "iptal icin 'red finans' yaz (Telegram icin kucultulmus kopya; yayinda tam kalite).",
            f"uzun_indir/uzun_{id_}_tg.mp4", 1280, 720)
        telegram.gonder("Kapak:", f"uzun_indir/uzun_{id_}_kapak.jpg")
        d["onizleme"] = True
        _yaz(d)
    except Exception as e:
        print(f">> uzun onizleme hatasi: {e}")
        telegram.gonder("Uzun video onizlemesi gonderilemedi, bana yaz.")


def yayinla():
    d = _oku()
    if not d or d.get("gun") != _bugun().isoformat() or d.get("durum") != "bekliyor":
        return
    import telegram
    import youtube_yukle as yy
    id_ = d["id"]
    try:
        reds = telegram.red_mesajlari(_bugun())
    except Exception as e:
        print(f">> red okuma: {e}")
        reds = []
    if "finans" in reds:
        d["durum"] = "iptal"
        _yaz(d)
        telegram.gonder("Uzun video: red dedin, yayinlanmadi.")
        return
    try:
        _indir(id_)
        yy.yukle_uzun(f"uzun_indir/uzun_{id_}.mp4", f"uzun_indir/uzun_{id_}_youtube.json", f"uzun_indir/uzun_{id_}_kapak.jpg",
                      kanal="finans", yayin=None)
        d["durum"] = "yuklendi"
        _yaz(d)
        telegram.gonder("Uzun video YouTube'da HERKESE ACIK yayinlandi. Studio'da kontrol et, yapay icerik kutusunu isaretle, yorumu sabitle.")
    except Exception as e:
        print(f">> uzun yayin hatasi: {e}")
        telegram.gonder("Uzun video yayinlanamadi (hata), bana yaz.")
        raise
