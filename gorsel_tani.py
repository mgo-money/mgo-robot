"""Bir aramanin neden video bulamadigini gosterir: kac sonuc, kac tanesi etiket/yasakli filtresine takildi."""
import collections
import os
import time

import robot

anahtar = robot.pixabay_anahtari()
cikti = []
for a in [x.strip() for x in os.environ.get("ARAMALAR", "").split(",") if x.strip()]:
    time.sleep(1.5)
    hits = robot._pixabay_ara("video", a, anahtar)
    uymayan = yasakli = 0
    yasak_sayac = collections.Counter()
    gecen = 0
    for h in hits:
        tags = h.get("tags", "")
        if not robot.etiket_uyar(a, tags):
            uymayan += 1
        elif robot._yasakli(a, tags):
            yasakli += 1
            kel = {k for e in tags.lower().split(",") for k in e.split()}
            for k in (kel & robot.YASAK_ETIKETLER) - set(a.lower().split()):
                yasak_sayac[k] += 1
        else:
            gecen += 1
    cikti.append(f"{a!r}: toplam={len(hits)} etiket_uymadi={uymayan} yasakli={yasakli} gecen={gecen} "
                 f"yasak_etiketler={dict(yasak_sayac.most_common(6))}")
    for h in hits[:3]:
        cikti.append(f"    ornek etiketler: {h.get('tags')}")
open("gorsel_tani.txt", "w", encoding="utf-8").write("\n".join(cikti) + "\n")
print("\n".join(cikti))
