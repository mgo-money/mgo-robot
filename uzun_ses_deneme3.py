"""Hazir profesyonel Turkce erkek sesler + senin sesin (sakin ayar). Telegram'a yollar. Kucuk metin = az kredi."""
import json, os, subprocess, requests
import robot as R, uzun_video as U, telegram as T
key = U.anahtar_oku(); H = {"xi-api-key": key, "Content-Type": "application/json"}
p = json.load(open("uzun_zengin.json", encoding="utf-8"))
metin = " ".join(p["sahneler"][0]["satirlar"][:3])
os.makedirs("ses_denemeleri", exist_ok=True)
HAFIF = ("highpass=f=70,highshelf=f=8000:g=-1,lowpass=f=14000,acompressor=threshold=-20dB:ratio=1.5:attack=25:release=250,loudnorm=I=-14:TP=-1.5:LRA=9")
def yap(vid, ad, ayar, model):
    r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}", params={"output_format": "mp3_44100_128"}, headers=H,
                      json={"text": metin, "model_id": model, "language_code": "tr", "voice_settings": ayar}, timeout=240)
    print(ad, r.status_code, r.text[:200] if r.status_code != 200 else "")
    if r.status_code != 200: return None
    ham = f"ses_denemeleri/{ad}_ham.mp3"; open(ham, "wb").write(r.content)
    cik = f"ses_denemeleri/{ad}.mp3"
    subprocess.run([R.ffmpeg_yolu(), "-y", "-loglevel", "error", "-i", ham, "-af", HAFIF, "-c:a", "libmp3lame", "-b:a", "256k", cik], check=True)
    return cik
def gonder(cik, ac):
    t, c = T._token(), T._chat()
    with open(cik, "rb") as f:
        r = requests.post(f"https://api.telegram.org/bot{t}/sendAudio", data={"chat_id": c, "title": ac, "caption": ac}, files={"audio": f}, timeout=120)
    print("telegram", ac, r.ok)

# 1) senin sesin, sakin ayar
c = yap("G6k0b3h89FXUrNHpj4Jz", "E_senin_sesin_sakin", {"stability": 0.75, "similarity_boost": 0.85, "style": 0.0, "speed": 1.0, "use_speaker_boost": True}, "eleven_multilingual_v2")
if c: gonder(c, "E: SENIN sesin, sakin ayar")
# 2) hazir profesyonel Turkce sesler
aday = []
for kat in ("professional", None):
    prm = {"language": "tr", "gender": "male", "page_size": 30, "sort": "usage_character_count_1y"}
    if kat: prm["category"] = kat
    r = requests.get("https://api.elevenlabs.io/v1/shared-voices", params=prm, headers=H, timeout=60)
    print("liste", kat, r.status_code, r.text[:150] if r.status_code != 200 else len(r.json().get("voices", [])))
    if r.status_code == 200:
        aday += [v for v in r.json().get("voices", []) if (v.get("use_case") or "") in ("narrative_story", "informative_educational", "news", "advertisement", "conversational", "") or True]
    if len(aday) >= 2: break
secilen = []
for v in aday:
    ad = (v.get("name") or "").lower()
    if v["voice_id"] in [s["voice_id"] for s in secilen]: continue
    secilen.append(v)
    if len(secilen) == 2: break
for i, v in enumerate(secilen):
    rr = requests.post(f"https://api.elevenlabs.io/v1/voices/add/{v['public_owner_id']}/{v['voice_id']}", headers=H, json={"new_name": f"MGO deneme {i+1}"}, timeout=60)
    print("ekle", v.get("name"), rr.status_code, rr.text[:200] if rr.status_code != 200 else "")
    vid = rr.json().get("voice_id") if rr.status_code == 200 else v["voice_id"]
    c = yap(vid, f"F{i+1}_hazir_ses", {"stability": 0.7, "similarity_boost": 0.8, "style": 0.0, "speed": 1.0, "use_speaker_boost": True}, "eleven_multilingual_v2")
    if c: gonder(c, f"F{i+1}: hazir profesyonel ses ({v.get('name')}, {v.get('descriptive') or v.get('use_case') or ''})")
