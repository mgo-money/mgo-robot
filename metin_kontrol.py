"""Bekleyen metinleri kurallara gore olcer. Kullanim: python metin_kontrol.py
Cikis kodu 1 = kurala uymayan metin var (duzeltilmeli).

Video formati: "mini finans belgeseli" - tek fikir, ilk 3 saniyede merak, hikaye, net cevap, guclu son."""
import json
import re
import os
import sys

KLASOR = os.path.dirname(os.path.abspath(__file__))
# Gercek videolardan olculen konusma hizi (kelime/saniye)
HIZ = {"money": 3.25, "finans": 1.9}
EN_KISA, EN_UZUN = 22, 58  # Mustafa karari 2026-11-07: Shorts en fazla 1 dakika, konuya gore degisir
ILK_SINIR = {"finans": 10, "money": 18}  # ilk cumle ~3 saniyede bitmeli
YASAK_SOZ = ("kesin", "kesinlikle", "garanti", "garantili", "guarantee", "guaranteed", "100%", "%100")
# Gorsel sorgularinda yasak: rastgele gulen insan/telefon/cocuk (konuyla alakasiz cikiyor), karanlik, gece
GORSEL_YASAK = ("smiling", "happy", "phone", "kid", "child", "boy", "girl", "baby", "night", "dark", "street", "traffic",
                "cartoon", "stressed", "tired", "sad", "supercar", "yacht", "villa", "jet", "youtube", "tiktok", "instagram")
KIMLIK_YASAK = ("youtube", "tiktok", "instagram")  # baska platform adi/logosu kapakta ve ekranda kullanilmaz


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
        for m in bekleyen:
            if m.get('format') == 'v2':
                print(f"  {m['id']} (v2 bicimi: ayri kurallar)")
                continue
            kelime, sure = tahmini_sure(m)
            notlar = []
            if not EN_KISA <= sure <= EN_UZUN:
                notlar.append(f"SURE {sure}s (hedef {EN_KISA}-{EN_UZUN}s)")
            if len(m.get("baslik", "")) > 100:
                notlar.append("BASLIK UZUN")
            tum = " ".join(x.get("konusma", "") + " " + x.get("ekran", "") for x in m["sahneler"]).lower()
            if any(re.search(r"(?<!\w)" + re.escape(k) + r"(?!\w)", tum) for k in YASAK_SOZ):
                notlar.append("KESINLIK SOZU VAR (kesin/garanti)")
            if len([x for x in (m.get("uzun_aciklama") or "").split("\n\n") if x.strip()]) < 4:
                notlar.append("UZUN ACIKLAMA 4 PARAGRAFTAN AZ")
            kapak_yazi = " ".join(m.get("kapak_gorsel") or []).lower()
            if any(k in kapak_yazi for k in KIMLIK_YASAK):
                notlar.append("KAPAK GORSELINDE BASKA PLATFORM ADI (youtube/tiktok/instagram) YOK OLMALI")
            if not m.get("kapak") or not (m.get("kapak_gorsel") or m.get("kapak_foto") or m.get("kapak_dosya")):
                notlar.append("KAPAK YOK")
            else:
                def _kel(x):
                    return {w[:5] for w in re.findall(r"[\wçğıöşü$%]+", x.replace("İ", "i").lower().replace("ı", "i").replace("*", "")) if len(w) >= 4}
                baslik_kel = _kel(m["baslik"].replace("#shorts", ""))
                eksik = baslik_kel - _kel(m["kapak"])
                if len(baslik_kel) - len(eksik) < 2 or len(eksik) > max(0, int(len(baslik_kel) * 0.15)):
                    notlar.append("KAPAK YAZISI BASLIGIN TAMAMINI SOYLEMELI (eksik kelimeler: " + ", ".join(sorted(eksik)) + ")")
            ilk_sahne = m["sahneler"][0] if m["sahneler"] else {}
            ilk = ilk_sahne.get("konusma", "")
            ilk_tum = ilk + " " + ilk_sahne.get("ekran", "")
            _bk = _kel(m["baslik"].replace("#shorts", "")) if "_kel" in dir() else set()
            if _bk and len(_bk & _kel(ilk)) < 2:
                notlar.append("ILK CUMLE BASLIKLA UYUMSUZ (basliktaki kelimeleri tekrar etmeli)")
            if "?" not in ilk and not re.search(r"\d", ilk_tum):
                notlar.append("ILK SAHNEDE MERAK SORUSU YA DA SOMUT RAKAM YOK")
            if len(ilk.split()) > ILK_SINIR[kanal]:
                notlar.append(f"ILK CUMLE UZUN (en fazla {ILK_SINIR[kanal]} kelime)")
            gs = [g for x in m["sahneler"] for g in (x.get("gorsel") or [])]
            kotu = sorted({g for g in gs for k in GORSEL_YASAK if re.search(r"\b" + k, g.lower())})
            if kotu and "luks" not in tum:
                notlar.append("YASAK GORSEL SORGUSU: " + ", ".join(kotu))
            if len(gs) != len(set(gs)) and len(m["sahneler"]) > 3:
                notlar.append("AYNI GORSEL SORGUSU TEKRAR EDIYOR (ayni goruntu iki kez cikar)")
            if m.get("seri"):
                notlar.append("SERI ALANI YOK OLMALI")
            if len(m["sahneler"]) < 5:
                notlar.append("SAHNE SAYISI AZ (en az 5: hook, merak, hikaye, cevap, kapanis)")
            if notlar:
                sorun = True
            print(f"  {m['id']} {kelime} kelime ~{sure}s  {m['baslik'][:50]}  {' | '.join(notlar) or 'tamam'}")
        if len(bekleyen) < 5:
            sorun = True
            print(f"  AZ METIN KALDI ({len(bekleyen)}) - yenileri eklenmeli")
    sys.exit(1 if sorun else 0)


if __name__ == "__main__":
    main()
