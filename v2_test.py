"""v2 bicimini robotun kendi fonksiyonlariyla dener; kuyruga/YouTube'a dokunmaz.
python v2_test.py bitcoin gumus ...   (yeni_metinler.json icindeki id'ler)"""
import json
import os
import subprocess
import sys

KLASOR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KLASOR)
import robot as R            # noqa: E402
import yeni_video            # noqa: E402

R._kullanilan_ekle = lambda *a, **k: None
CIKTI = os.path.join(KLASOR, "efekt_testi", "cikti")
os.makedirs(CIKTI, exist_ok=True)
os.makedirs(R.GECICI_KLASOR, exist_ok=True)


def bir(metin):
    ad = metin["id"]
    ses = os.path.join(R.GECICI_KLASOR, "ses.mp3")
    tam = " ".join(s["konusma"] for s in metin["sahneler"])
    R.mesaj(f"=== {ad} ===")
    hiza = R.sesi_olustur(tam, R.KANALLAR["finans"], ses)
    hiza = R.sesi_sikilastir(ses, hiza)
    R.ses_isle(ses, R.KANALLAR['finans'])
    video = os.path.join(CIKTI, f"finans_{ad}.mp4")
    yeni_video.video_yap(R, "finans", metin, ses, hiza, video)
    R.youtube_bilgisi_yaz("finans", metin, video)
    yeni_video.aciklamaya_ekle(video, yeni_video.video_yap.lisanslar)
    yeni_video.kapak_yap(metin, os.path.join(CIKTI, f"finans_{ad}_kapak.jpg"), R)
    sorunlar = R.kalite_kontrolu(video, ses, ())
    R.mesaj("KALITE: " + (" | ".join(sorunlar) or "sorun yok"))
    sure = R.ses_suresi(video)
    for i, oran in enumerate((0.1, 0.25, 0.4, 0.55, 0.7, 0.85, 0.97)):
        subprocess.run([R.ffmpeg_yolu(), "-y", "-loglevel", "error", "-ss", f"{sure * oran:.2f}", "-i", video,
                        "-frames:v", "1", "-vf", "scale=360:-1", os.path.join(CIKTI, f"finans_{ad}_k{i}.jpg")])
    if os.environ.get("TG_GONDER"):
        try:
            import telegram
            telegram.gonder_video(f"TEST (yeni tarz: arkada para klibi): {ad}. Yayinlanmayacak.", video)
        except Exception as e:
            R.mesaj(f"Telegram: {e}")
    for uz in (".json", "_youtube.txt"):
        yol = os.path.join(CIKTI, f"finans_{ad}{uz}")
        if os.path.exists(os.path.splitext(video)[0] + uz):
            os.replace(os.path.splitext(video)[0] + uz, yol)


def main():
    with open(os.path.join(KLASOR, "yeni_metinler.json"), encoding="utf-8") as f:
        tum = {m["id"]: m for m in json.load(f)}
    with open(os.path.join(KLASOR, "metinler.json"), encoding="utf-8") as f:   # canli kuyruktaki metinler de denenebilsin (kuyruga dokunmadan)
        for m in json.load(f):
            if m.get("kanal") == "finans":
                tum.setdefault(m["id"], m)
    for ad in sys.argv[1:]:
        try:
            bir(tum[ad])
        except SystemExit:
            R.mesaj(f"HATA: {ad} yapilamadi")
        except Exception as e:
            R.mesaj(f"HATA: {ad}: {e}")


if __name__ == "__main__":
    main()
