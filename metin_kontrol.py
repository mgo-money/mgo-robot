"""Bekleyen metinleri kurallara gore olcer. Kullanim: python metin_kontrol.py
Cikis kodu 1 = kurala uymayan metin var (duzeltilmeli)."""
import json
import os
import sys

KLASOR = os.path.dirname(os.path.abspath(__file__))
# Gercek videolardan olculen konusma hizi (kelime/saniye)
HIZ = {"money": 3.25, "finans": 1.9}
EN_KISA, EN_UZUN = 20, 32


def tahmini_sure(metin):
    kelime = sum(len(s.get("konusma", "").split()) for s in metin["sahneler"])
    return kelime, round(kelime / HIZ[metin["kanal"]] + 1, 1)


def main():
    with open(os.path.join(KLASOR, "metinler.json"), encoding="utf-8") as f:
        metinler = json.load(f)
    sorun = False
    for kanal in HIZ:
        bekleyen = [m for m in metinler if m.get("kanal") == kanal and not m.get("yapildi")]
        print(f"{kanal}: {len(bekleyen)} bekleyen metin")
        onceki = None
        for m in bekleyen:
            kelime, sure = tahmini_sure(m)
            notlar = []
            if not EN_KISA <= sure <= EN_UZUN:
                notlar.append(f"SURE {sure}s (hedef {EN_KISA}-{EN_UZUN}s)")
            if len(m.get("baslik", "")) > 70:
                notlar.append("BASLIK UZUN")
            seri = m.get("seri", "A")
            if onceki == seri:
                notlar.append("A/B SIRASI BOZUK")
            onceki = seri
            if not m.get("kapak") or not m.get("kapak_gorsel"):
                notlar.append("KAPAK YOK")
            if not m["sahneler"] or "?" not in m["sahneler"][-1].get("konusma", ""):
                notlar.append("SONDA SORU YOK")
            if notlar:
                sorun = True
            print(f"  {m['id']} [{seri}] {kelime} kelime ~{sure}s  {m['baslik'][:50]}  {' | '.join(notlar) or 'tamam'}")
        if len(bekleyen) < 4:
            sorun = True
            print(f"  AZ METIN KALDI ({len(bekleyen)}) - yenileri eklenmeli")
    sys.exit(1 if sorun else 0)


if __name__ == "__main__":
    main()
