"""Senin sesin: sert harf sonlarindaki hisirtiyi azaltma denemesi. G = v2 model, H = v4 model; ikisinde de guclu de-esser + yumusak ust sinir."""
import json, os, subprocess, requests
import numpy as np
import robot as R, uzun_video as U, telegram as T
key = U.anahtar_oku(); Hd = {"xi-api-key": key, "Content-Type": "application/json"}
p = json.load(open("uzun_zengin.json", encoding="utf-8"))
metin = " ".join(p["sahneler"][0]["satirlar"][:3])
os.makedirs("ses_denemeleri", exist_ok=True)
VOICE = "G6k0b3h89FXUrNHpj4Jz"
GUCLU = ("highpass=f=75,equalizer=f=170:t=q:w=1:g=-1.5,"
         "deesser=i=1.0:m=0.75:f=0.55,deesser=i=0.8:m=0.6:f=0.7,"
         "equalizer=f=6500:t=q:w=1.2:g=-3,highshelf=f=8500:g=-6,lowpass=f=10500,"
         "acompressor=threshold=-21dB:ratio=1.6:attack=20:release=250,loudnorm=I=-14:TP=-1.5:LRA=9")
def hf(yol):  # 5-10 kHz enerji orani (dusuk = daha az hisirti)
    r = subprocess.run([R.ffmpeg_yolu(), "-loglevel", "error", "-i", yol, "-f", "f32le", "-ac", "1", "-ar", "22050", "-"], capture_output=True)
    x = np.frombuffer(r.stdout, dtype=np.float32); f = np.abs(np.fft.rfft(x)) ** 2; fr = np.fft.rfftfreq(len(x), 1 / 22050)
    return round(10 * np.log10(f[(fr >= 5000) & (fr < 10500)].sum() / f.sum()), 1)
def yap(ad, model, ayar):
    r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}", params={"output_format": "mp3_44100_192"}, headers=Hd,
                      json={"text": metin, "model_id": model, "language_code": "tr", "voice_settings": ayar}, timeout=240)
    print(ad, r.status_code, r.text[:150] if r.status_code != 200 else "")
    if r.status_code != 200: return
    ham = f"ses_denemeleri/{ad}_ham.mp3"; open(ham, "wb").write(r.content)
    cik = f"ses_denemeleri/{ad}.mp3"
    subprocess.run([R.ffmpeg_yolu(), "-y", "-loglevel", "error", "-i", ham, "-af", GUCLU, "-c:a", "libmp3lame", "-b:a", "256k", cik], check=True)
    print(ad, "hisirti olcusu ham", hf(ham), "islenmis", hf(cik))
    t, c = T._token(), T._chat()
    with open(cik, "rb") as f:
        rr = requests.post(f"https://api.telegram.org/bot{t}/sendAudio", data={"chat_id": c, "title": ad, "caption": ad}, files={"audio": f}, timeout=120)
    print("telegram", ad, rr.ok)
yap("G_senin_sesin_v2_temiz", "eleven_multilingual_v2", {"stability": 0.75, "similarity_boost": 0.85, "style": 0.0, "speed": 1.0, "use_speaker_boost": False})
yap("H_senin_sesin_v4_temiz", "eleven_v4", {"stability": 0.75, "similarity_boost": 0.85, "style": 0.0, "speed": 1.0, "use_speaker_boost": False})
