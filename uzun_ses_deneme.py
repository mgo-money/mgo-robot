"""Uzun video ses denemesi: A = videodaki gibi (parcali + tum dosyaya filtre), B = tek seferde okunmus (Shorts gibi) + filtre. Telegram'a yollar."""
import json, os, subprocess, requests
import robot as R, uzun_video as U, telegram as T
kanal = R.KANALLAR["finans"]; kanal["ses_filtresi"] = True
p = json.load(open("uzun_zengin.json", encoding="utf-8"))
satirlar = p["sahneler"][0]["satirlar"] + p["sahneler"][1]["satirlar"][:2]
metin = " ".join(satirlar)
os.makedirs("ses_denemeleri", exist_ok=True)

def filtre(girdi, cikti):
    subprocess.run([R.ffmpeg_yolu(), "-y", "-loglevel", "error", "-i", girdi, "-af", R.SES_FILTRESI, "-c:a", "libmp3lame", "-b:a", "192k", cikti], check=True)

# A: videodaki yol (<=400 karakterlik parcalar, birlestir, sonra filtre)
parca, mevcut, uz = [], [], 0
for s in satirlar:
    if mevcut and uz + len(s) > 400:
        parca.append(" ".join(mevcut)); mevcut, uz = [], 0
    mevcut.append(s); uz += len(s) + 1
if mevcut: parca.append(" ".join(mevcut))
dosyalar = [U.tts_parca(m, kanal)[0] for m in parca]
liste = "ses_denemeleri/liste.txt"
open(liste, "w").write("".join(f"file '{os.path.abspath(d)}'\n" for d in dosyalar))
subprocess.run([R.ffmpeg_yolu(), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", liste, "-c:a", "libmp3lame", "-b:a", "192k", "ses_denemeleri/a_ham.mp3"], check=True)
filtre("ses_denemeleri/a_ham.mp3", "ses_denemeleri/A_videodaki_gibi.mp3")

# B: tek seferde (Shorts yolu)
b = U.tts_parca(metin, kanal)[0]
filtre(b, "ses_denemeleri/B_tek_seferde.mp3")

t, c = T._token(), T._chat()
for ad, ac in (("A_videodaki_gibi", "A: videodaki gibi"), ("B_tek_seferde", "B: tek seferde okunmus")):
    with open(f"ses_denemeleri/{ad}.mp3", "rb") as f:
        r = requests.post(f"https://api.telegram.org/bot{t}/sendAudio", data={"chat_id": c, "title": ac, "caption": ac}, files={"audio": f}, timeout=120)
    print(ad, r.ok)
