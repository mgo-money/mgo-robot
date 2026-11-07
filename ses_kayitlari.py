"""Mustafa 7-10 seslerinin orneklerini ElevenLabs'ten indirir, tek dosyada birlestirir (klon icin). Anahtar: anahtar.txt"""
import os, subprocess, requests
anahtar = open("anahtar.txt").read().strip()
H = {"xi-api-key": anahtar}
os.makedirs("ses_kayit_cikti", exist_ok=True)
vs = requests.get("https://api.elevenlabs.io/v1/voices", headers=H, timeout=60).json().get("voices", [])
print("Sesler:", [(v["name"], v.get("category")) for v in vs])
for v in vs:
    if v["name"].lower().startswith("mustafa"): print("SESKIMLIK", v["name"], v["voice_id"])
dosyalar = []
for v in sorted(vs, key=lambda x: x["name"]):
    if v["name"].strip().lower() in ("mustafa 6", "mustafa 7", "mustafa 8", "mustafa 9", "mustafa 10"):
        d = requests.get(f"https://api.elevenlabs.io/v1/voices/{v['voice_id']}", headers=H, timeout=60).json()
        for s in d.get("samples") or []:
            r = requests.get(f"https://api.elevenlabs.io/v1/voices/{v['voice_id']}/samples/{s['sample_id']}/audio", headers=H, timeout=120)
            print(v["name"], s.get("file_name"), s.get("duration_secs"), r.status_code, len(r.content))
            if r.status_code == 200 and len(r.content) > 1000:
                yol = f"ses_kayit_cikti/{v['name'].replace(' ', '_')}_{len(dosyalar)}.mp3"
                open(yol, "wb").write(r.content)
                dosyalar.append(yol)
print("indirilen:", dosyalar)
if dosyalar:
    liste = "ses_kayit_cikti/liste.txt"
    open(liste, "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in dosyalar))
    import imageio_ffmpeg
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", liste,
                    "-ar", "44100", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "192k", "ses_kayit_cikti/birlesik.mp3"], check=True)
