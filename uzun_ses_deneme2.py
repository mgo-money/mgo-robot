"""Ayni metin (onbellekten, kredi harcamaz): C = hic filtre yok, D = hafif filtre (gurultu giderici/click yok)."""
import json, subprocess, requests
import robot as R, uzun_video as U, telegram as T
kanal = R.KANALLAR["finans"]
p = json.load(open("uzun_zengin.json", encoding="utf-8"))
satirlar = p["sahneler"][0]["satirlar"] + p["sahneler"][1]["satirlar"][:2]
ham = U.tts_parca(" ".join(satirlar), kanal)[0]
HAFIF = ("highpass=f=70,equalizer=f=160:t=q:w=1:g=-1.5,highshelf=f=8000:g=-2,lowpass=f=14000,"
         "acompressor=threshold=-20dB:ratio=1.6:attack=25:release=250,loudnorm=I=-14:TP=-1.5:LRA=9")
import os; os.makedirs("ses_denemeleri", exist_ok=True)
subprocess.run([R.ffmpeg_yolu(), "-y", "-loglevel", "error", "-i", ham, "-c:a", "libmp3lame", "-b:a", "256k", "ses_denemeleri/C_filtresiz.mp3"], check=True)
subprocess.run([R.ffmpeg_yolu(), "-y", "-loglevel", "error", "-i", ham, "-af", HAFIF, "-c:a", "libmp3lame", "-b:a", "256k", "ses_denemeleri/D_hafif_filtre.mp3"], check=True)
t, c = T._token(), T._chat()
for ad, ac in (("C_filtresiz", "C: hic filtre yok"), ("D_hafif_filtre", "D: hafif filtre (hisirti giderici yok)")):
    with open(f"ses_denemeleri/{ad}.mp3", "rb") as f:
        r = requests.post(f"https://api.telegram.org/bot{t}/sendAudio", data={"chat_id": c, "title": ac, "caption": ac}, files={"audio": f}, timeout=120)
    print(ad, r.ok)
