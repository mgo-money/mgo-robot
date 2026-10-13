# GitHub'da her gun calisan akis: videolari yap -> YouTube'a planla -> 18:00'de Instagram'a koy.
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
    print(">> " + y, flush=True)


def video_yap(kanal):
    once = set(glob.glob(os.path.join(KLASOR, "videolar", f"{kanal}_*.mp4")))
    r = subprocess.run([sys.executable, os.path.join(KLASOR, "robot.py"), kanal], capture_output=True, text=True)
    print(r.stdout[-3000:], r.stderr[-2000:], flush=True)
    yeni = set(glob.glob(os.path.join(KLASOR, "videolar", f"{kanal}_*.mp4"))) - once
    if not yeni or "KALITE UYARISI" in r.stdout:
        mesaj(f"{kanal}: video yok ya da kalite uyarisi var, yuklenmeyecek")
        return None
    return os.path.basename(sorted(yeni)[-1])


def main():
    import youtube_yukle as yy
    saat = os.environ.get("YAYIN_SAATI", "18:00")
    bugun = dt.datetime.now(TR).date()
    yayin = dt.datetime.combine(bugun, dt.time.fromisoformat(saat), TR)
    hazir = {}
    for kanal in ("money", "finans"):
        v = video_yap(kanal)
        if v:
            hazir[kanal] = v
            gelecek = yayin if yayin > dt.datetime.now(TR) + dt.timedelta(minutes=20) else None
            yy.yukle(v, gelecek.isoformat() if gelecek else None)
    if not hazir:
        return
    bekle = (yayin - dt.datetime.now(TR)).total_seconds()
    if bekle > 0:
        mesaj(f"Instagram icin {int(bekle // 60)} dakika bekleniyor...")
        time.sleep(bekle)
    for kanal, v in hazir.items():
        try:
            yy.ig_yukle(v, kanal)
        except Exception as e:
            mesaj(f"Instagram hatasi ({kanal}): {e}")


if __name__ == "__main__":
    main()
