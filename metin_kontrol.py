"""Bekleyen metinleri kurallara gore olcer. Kullanim: python metin_kontrol.py
Cikis kodu 1 = kurala uymayan metin var (duzeltilmeli)."""
import json
import re
import os
import sys

KLASOR = os.path.dirname(os.path.abspath(__file__))
# Gercek videolardan olculen konusma hizi (kelime/saniye)
HIZ = {"money": 3.25, "finans": 1.9}
EN_KISA, EN_UZUN = 20, 32
ILK_SINIR = {"finans": 12, "money": 17}  # ilk cumle ~2-3 saniyede bitmeli
DONGU = ["B", "A", "C"]  # B = Gelir Kapisi / Income Unlocked, A = Para Dersi / Money Lesson, C = Piyasa Okulu / Market School
YASAK_SOZ = ("kesin", "kesinlikle", "garanti", "garantili", "guarantee", "guaranteed", "100%", "%100")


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
            if len(m.get("baslik", "")) > 100:
                notlar.append("BASLIK UZUN")
            seri = m.get("seri", "A")
            if onceki and DONGU[(DONGU.index(onceki) + 1) % 3] != seri if onceki in DONGU and seri in DONGU else False:
                notlar.append("SERI SIRASI BOZUK (Gelir Kapisi > Para Dersi > Piyasa Okulu)")
            tum = " ".join(x.get("konusma", "") + " " + x.get("ekran", "") for x in m["sahneler"]).lower()
            if any(re.search(r"(?<!\w)" + re.escape(k) + r"(?!\w)", tum) for k in YASAK_SOZ):
                notlar.append("KESINLIK SOZU VAR (kesin/garanti)")
            onceki = seri
            if len([x for x in (m.get("uzun_aciklama") or "").split("\n\n") if x.strip()]) < 8:
                notlar.append("UZUN ACIKLAMA 8 PARAGRAFTAN AZ")
            luks = ("luxury", "lamborghini", "ferrari", "supercar", "sports car", "yacht", "villa", "mansion", "private jet", "rolls")
            if seri in ("A", "C") and any(k in " ".join(m.get("kapak_gorsel") or []).lower() for k in luks):
                notlar.append("PARA DERSI/PIYASA OKULU KAPAGINDA LUKS GORSEL (konuyu gosteren gorsel olmali)")
            if seri in ("A", "C"):
                try:
                    kut = json.load(open(os.path.join(KLASOR, "kapak_kutuphane.json"), encoding="utf-8"))
                    luks_id = {i for t in ("luks_araba", "dubai", "abd_luks") for i in kut.get(t, [])}
                    if m.get("kapak_foto") in luks_id:
                        notlar.append("PARA DERSI/PIYASA OKULU KAPAK FOTOSU LUKS (konuya uygun foto secilmeli)")
                except Exception:
                    pass
            if not m.get("kapak") or not m.get("kapak_gorsel"):
                notlar.append("KAPAK YOK")
            ilk = m["sahneler"][0].get("konusma", "") if m["sahneler"] else ""
            if "?" not in ilk:
                notlar.append("ILK CUMLE SORU DEGIL (basta merak sorusu + 'bak nasil' sozu olmali)")
            if len(ilk.split()) > ILK_SINIR[kanal]:
                notlar.append(f"ILK CUMLE UZUN (en fazla {ILK_SINIR[kanal]} kelime)")
            son = m["sahneler"][-1].get("konusma", "") if m["sahneler"] else ""
            if "MGO" not in son:
                notlar.append("SONDA TAKIP CAGRISI YOK")
            if "?" in son:
                notlar.append("SONDA SORU VAR (kaldirilmali)")
            if notlar:
                sorun = True
            print(f"  {m['id']} [{seri}] {kelime} kelime ~{sure}s  {m['baslik'][:50]}  {' | '.join(notlar) or 'tamam'}")
        if len(bekleyen) < 4:
            sorun = True
            print(f"  AZ METIN KALDI ({len(bekleyen)}) - yenileri eklenmeli")
    sys.exit(1 if sorun else 0)


if __name__ == "__main__":
    main()
