# 3 Turkce sesle kisa deneme sesleri yapar ("ses_denemeleri" klasorune)

import os
import sys

from elevenlabs.client import ElevenLabs

KLASOR = os.path.dirname(os.path.abspath(__file__))
CIKIS = os.path.join(KLASOR, "ses_denemeleri")
os.makedirs(CIKIS, exist_ok=True)

with open(os.path.join(KLASOR, "anahtar.txt"), encoding="utf-8-sig") as f:
    istemci = ElevenLabs(api_key=f.read().strip())

METIN = ("Paran yastık altında dururken neden eriyor? Cevap tek kelime: enflasyon. "
         "Bugün yüz liraya aldığın şey, seneye yüz elli lira olabilir.")

SESLER = {
    "1-Fatih": "7VqWGAWwo2HMrylfKrcm",
    "2-Adam": "J17lijyP1BHYcM7ld0Rg",
    "3-Doga": "IuRRIAcbQK5AQk1XevPj",
}

hata = False
for ad, ses_id in SESLER.items():
    try:
        parcalar = istemci.text_to_speech.convert(
            voice_id=ses_id, model_id="eleven_multilingual_v2",
            text=METIN, output_format="mp3_44100_128",
        )
        with open(os.path.join(CIKIS, ad + ".mp3"), "wb") as f:
            for p in parcalar:
                if p:
                    f.write(p)
        print(">> Hazir:", ad)
    except Exception as e:
        hata = True
        print(">> HATA:", ad, "-", str(e)[:300])

print(">> BITTI! Claude'a 'bitti' yazabilirsin." if not hata else ">> Bazi sesler olmadi, Claude'a 'bitti' yaz.")
