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
    mesaj(f"{kanal}: kalite uyarisi devam ediyor, yuklenmeyecek")
    return None


def main():
    import youtube_yukle as yy
    test = os.environ.get("TEST") == "1"
    saat = os.environ.get("YAYIN_SAATI", "18:00")
    bugun = dt.datetime.now(TR).date()
    yayin = dt.datetime.combine(bugun, dt.time.fromisoformat(saat), TR)
    hazir = {}
    if test:
        mesaj("TEST: son Ingilizce metin yeniden yapiliyor (yukleme yok)")
        yol = os.path.join(KLASOR, "metinler.json")
        with open(yol, encoding="utf-8") as f:
            m = json.load(f)
        son = [e for e in m if e["kanal"] == "money"][-1]
        son["yapildi"] = False
        with open(yol, "w", encoding="utf-8") as f:
            json.dump(m, f, ensure_ascii=False, indent=2)
        v = video_yap("money")
        mesaj(f"TEST BITTI: {v}" if v else "TEST HATA")
        return
    # Onceden hazirlanip YouTube'a yuklenmis, Instagram'i bekleyen videolar
    plan_yolu = os.path.join(KLASOR, "ig_plan.json")
    if os.path.exists(plan_yolu):
        with open(plan_yolu, encoding="utf-8") as f:
            plan = json.load(f)
        for p in plan:
            if p.get("tarih") == bugun.isoformat() and not p.get("yapildi"):
                hazir[p["kanal"]] = p["video"]
                p["yapildi"] = True
        with open(plan_yolu, "w", encoding="utf-8") as f:
            json.dump(plan, f, ensure_ascii=False, indent=2)
    for kanal in ("money", "finans"):
        if kanal in hazir:
            continue
        v = video_yap(kanal)
        if v:
            hazir[kanal] = v
            gelecek = yayin if yayin > dt.datetime.now(TR) + dt.timedelta(minutes=20) else None
            yy.yukle(v, gelecek.isoformat() if gelecek else None)
    if not hazir:
        mesaj("Bugun yayinlanacak video yok")
        with open(os.path.join(KLASOR, "son_durum.json"), "w", encoding="utf-8") as f:
            json.dump({"tarih": bugun.isoformat(), "not": "video yok (metin bitti ya da kalite sorunu)"}, f)
        sys.exit(1)
    bekle = (yayin - dt.datetime.now(TR)).total_seconds()
    if bekle > 0:
        mesaj(f"Instagram icin {int(bekle // 60)} dakika bekleniyor...")
        time.sleep(bekle)
    durum = {"tarih": bugun.isoformat(), "youtube": {}, "instagram": {}}
    def kayitta(anahtar, video):
        try:
            with open(os.path.join(KLASOR, "yuklenenler.json"), encoding="utf-8") as f:
                return any(x.get("video") == video and x.get(anahtar) for x in json.load(f))
        except Exception:
            return False
    for kanal, v in hazir.items():
        try:
            yy.ig_yukle(v, kanal)
        except Exception as e:
            mesaj(f"Instagram hatasi ({kanal}): {e}")
        durum["instagram"][kanal] = "tamam" if kayitta("instagram_id", v) else "HATA"
        durum["youtube"][kanal] = "tamam" if kayitta("youtube_id", v) else "HATA"
    for kanal in ("money", "finans"):
        if kanal not in hazir:
            durum["youtube"][kanal] = "HATA (video yapilamadi)"
    with open(os.path.join(KLASOR, "son_durum.json"), "w", encoding="utf-8") as f:
        json.dump(durum, f, ensure_ascii=False, indent=2)
    if "HATA" in json.dumps(durum):
        mesaj("SORUN VAR: " + json.dumps(durum, ensure_ascii=False))
        sys.exit(1)


if __name__ == "__main__":
    main()
