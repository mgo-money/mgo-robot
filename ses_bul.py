# ElevenLabs ses kutuphanesindeki en populer Turkce sesleri listeler
# Sonucu "turkce_sesler.json" dosyasina yazar (Claude okuyup secer)

import json
import os

import requests

KLASOR = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(KLASOR, "anahtar.txt"), encoding="utf-8-sig") as f:
    anahtar = f.read().strip()

sonuc = {}
for dil in ["tr"]:
    yanit = requests.get(
        "https://api.elevenlabs.io/v1/shared-voices",
        headers={"xi-api-key": anahtar},
        params={"language": dil, "page_size": 40, "sort": "usage_character_count_1y"},
        timeout=30,
    )
    print(">> Durum kodu:", yanit.status_code)
    if yanit.status_code != 200:
        print(yanit.text[:500])
        sonuc[dil] = {"hata": yanit.status_code, "mesaj": yanit.text[:500]}
        continue
    sesler = []
    for s in yanit.json().get("voices", []):
        sesler.append({
            "ad": s.get("name"),
            "voice_id": s.get("voice_id"),
            "public_owner_id": s.get("public_owner_id"),
            "cinsiyet": s.get("gender"),
            "yas": s.get("age"),
            "aksan": s.get("accent"),
            "kullanim": s.get("use_case"),
            "tanim": (s.get("description") or "")[:200],
            "kullanim_1y": s.get("usage_character_count_1y"),
            "dil": s.get("language"),
        })
    sonuc[dil] = sesler
    print(f">> {len(sesler)} Turkce ses bulundu.")

with open(os.path.join(KLASOR, "turkce_sesler.json"), "w", encoding="utf-8") as f:
    json.dump(sonuc, f, ensure_ascii=False, indent=2)

print(">> BITTI! Claude'a 'bitti' yazabilirsin.")
