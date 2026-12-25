"""Togg Short: gorselleri hazirlar + metinler.json'a 'togg' girdisini ekler (tekrar calistirilabilir)."""
import json
from PIL import Image, ImageOps

U = "/mnt/user-data/uploads/"
KAYNAK = {"kapak": "8d0208d6-image.png", "konsept": "4bce4989-image.jpg", "t10x": "41fba435-image.webp",
          "mavi": "0b8bf6d4-image.jpg", "anadolu": "fc0f090e-image.jpg", "tvf": "f658016d-image.jpg",
          "turkcell": "6028f84a-image.webp", "emir": "1f202899-image.webp", "frankfurt": "55dded88-image.webp",
          "aa": "3b13f1a6-image.jpg", "exit": "4bfbe5eb-image.webp", "grafik": "8bd05070-image.jpg"}
for ad, dosya in KAYNAK.items():
    im = ImageOps.exif_transpose(Image.open(U + dosya))
    if im.mode in ("RGBA", "LA", "P"):                      # seffaf arka plan beyaza oturtulur (siyah olmasin)
        im = im.convert("RGBA"); zem = Image.new("RGBA", im.size, (255, 255, 255, 255)); zem.alpha_composite(im); im = zem
    im = im.convert("RGB")
    if ad in ("kapak", "mavi"):
        im = im.resize((1080, 1920), Image.LANCZOS)
    im.save(f"ozel/togg_{ad}.jpg", quality=95)

def T(m, x, y, b, r, bas, son=None, g="fade"):
    d = {"n": "yazi", "metin": m, "x": x, "y": y, "boyut": b, "renk": r, "bas": bas, "giris": g}
    if son: d["son"] = son
    return d
B, A, K = [255, 255, 255], [227, 179, 65], [226, 72, 61]
P = lambda d, bas=0.1: {"dosya": f"ozel/togg_{d}.jpg", "bas": bas}
def FX(satir, an, y=270, boyut=80, ofs=0.0):
    return {"tip": "yazi", "satirlar": [satir] if isinstance(satir, str) else satir, "an": an, "ofs": ofs, "y": y, "boyut": boyut}
S = []
S.append({"konusma": "Yerli Türk markası Togg iflas mı ediyor? Çünkü iki kurucu ortak şirketten çıktı!", "ozel": ["ozel/togg_mavi.jpg"],
          "fx": [FX(["TOGG İFLAS", "Mİ EDİYOR?"], "iflas", 330, 120, 0.0)]})
S.append({"konusma": "Anadolu Grubu ve Vestel, yüzde 23'lük paylarını", "pano": [P("anadolu")],
          "fx": [FX("ANADOLU GRUBU + VESTEL", "Anadolu", 270, 62)]})
S.append({"konusma": "184'er milyon euroya sattı.",
          "cizim": {"zemin": "pano", "ogeler": [
              T("HER BİRİ", 540, 300, 80, B, 0.0), T("184 MİLYON €", 540, 560, 150, A, 0.4),
              T("%23 PAY", 540, 800, 100, B, 1.0)]}})
S.append({"konusma": "İkisi de bunu kâr olarak yazdı.",
          "cizim": {"zemin": "pano", "ogeler": [
              T("KÂR YAZDILAR", 540, 300, 110, A, 0.0),
              T("NET KÂRA KATKI", 540, 580, 64, B, 0.7),
              T("~6 MİLYAR ₺", 540, 760, 140, A, 0.9)]}})
S.append({"konusma": "Alıcılar Türkiye Varlık Fonu ve Turkcell.", "pano": [P("tvf", 0.1), P("turkcell", 2.0)],
          "fx": [FX("ALICILAR", "Alıcılar", 270, 90)]})
S.append({"konusma": "Muhalefet milletvekili Murat Emir'e göre", "pano": [P("emir")],
          "fx": [FX("MURAT EMİR İDDİASI", "Murat", 270, 76)]})
S.append({"konusma": "Togg son üç yılda 32,5 milyar lira zarar etti.",
          "cizim": {"zemin": "pano", "ogeler": [
              T("SON 3 YIL", 540, 300, 90, B, 0.0), T("32,5 MİLYAR ₺", 540, 560, 140, K, 0.5),
              T("ZARAR İDDİASI", 540, 800, 90, B, 1.2)]}})
S.append({"konusma": "Almanya'da yılın ilk altı ayında sadece 197 araç satıldı.", "pano": [P("frankfurt")],
          "fx": [FX(["ALMANYA: 6 AYDA", "197 ARAÇ"], "ilk", 300, 84)]})
S.append({"konusma": "Ama Türkiye'de satışlar büyüyor:", "pano": [P("aa")],
          "fx": [FX("TÜRKİYE'DE SATIŞ BÜYÜYOR", "Türkiye'de", 270, 62)]})
S.append({"konusma": "2025'te 39 bin,", "pano": [P("t10x")],
          "fx": [FX(["2025", "39 BİN ADET"], "2025'te", 300, 84)]})
S.append({"konusma": "2026'nın ilk on bir ayında yaklaşık 51 bin adet.", "ozel": ["ozel/togg_mavi.jpg"],
          "fx": [FX(["2026 İLK 11 AY", "~51 BİN ADET"], "2026'nın", 330, 96)]})
S.append({"konusma": "Turkcell'in bilançosu da Togg'un yılın ilk çeyreğinde kâra geçmiş olabileceğini gösteriyor.",
          "pano": [P("turkcell", 0.1), P("grafik", 2.9)], "fx": [FX("KÂRA GEÇMİŞ Mİ?", "kâra", 270, 84)]})
S.append({"konusma": "Finans dilinde buna exit denir: ortak, şirket büyümeden önce paraya geçer.", "pano": [P("exit")],
          "fx": [FX("EXIT = ÇIKIŞ", "exit", 270, 96)]})
S.append({"konusma": "Yani ortada iflas açıklaması yok, ama ortaklar kapıdan çıkıyor.", "pano": [P("konsept")],
          "fx": [FX("İFLAS AÇIKLAMASI YOK", "iflas", 270, 76)]})
S.append({"konusma": "Kimi batan gemiden kaçıyorlar diyor, kimi tepede sattılar diyor.",
          "cizim": {"zemin": "pano", "ogeler": [
              T("BATAN GEMİDEN", 270, 330, 52, B, 0.0), T("KAÇTILAR", 270, 470, 88, K, 0.3),
              T("TEPEDE", 810, 330, 52, B, 2.5), T("SATTILAR", 810, 470, 88, A, 2.8)]}})
S.append({"konusma": "Peki sizce Togg iflas eder mi, yoksa başarılı mı olur? Yorumlarda buluşalım!",
          "fx": [{"tip": "yorum", "satirlar": ["İFLAS Mİ?"], "an": "iflas", "ofs": -0.1, "y": 1000}],
          "cizim": {"zemin": "pano", "ogeler": [
              T("SİZCE", 540, 120, 100, B, 0.2), T("TOGG", 540, 270, 150, A, 0.5)]}})

d = json.load(open("metinler.json", encoding="utf-8"))
d = [v for v in d if v.get("id") != "togg"]
d.append({"id": "togg", "kanal": "finans", "format": "v2", "muzik": "hareketli", "muzik_carpan": 2.0, "yapildi": False, "uyari_kabul": True,
  "baslik": "Togg İflas mı Ediyor? Anadolu Grubu ve Vestel 184'er Milyon € Alıp Çıktı! #shorts",
  "aciklama": "Togg'un iki kurucu ortağı Anadolu Grubu ve Vestel, yüzde 23'lük paylarını 184'er milyon euroya Türkiye Varlık Fonu ve Turkcell'e devretti (3 Aralık 2026). Muhalefet milletvekili Murat Emir, Togg'un son üç yılda 32,5 milyar lira zarar ettiğini iddia etti. Almanya'da 2026'nın ilk 6 ayında 197 araç satıldı; Türkiye'de 2025'te yaklaşık 39 bin, 2026'nın ilk 11 ayında yaklaşık 51 bin adet satış bildirildi. Turkcell'in ilk çeyrek raporu Togg'un kâra geçmiş olabileceğini gösteriyor. Togg için iflas açıklaması yoktur; soru bu kanalın tartışma sorusudur. Exit, ortağın şirketten çıkışı demektir. Genel bilgidir; yatırım tavsiyesi değildir.\n\nKapak görseli yapay zekâ ile üretilmiştir; videodaki marka görselleri ilgili kuruluşlara aittir.",
  "etiketler": ["togg", "togg iflas", "togg ortaklar", "togg zarar", "anadolu grubu togg", "vestel togg", "togg satış", "togg almanya", "yerli otomobil", "türkiye varlık fonu", "turkcell togg", "ekonomi"],
  "kaynaklar": ["KAP açıklamaları: Anadolu Grubu ve Vestel Togg pay devri (3 Aralık 2026); Murat Emir açıklaması (4 Aralık 2026); Togg Türkiye satış verileri (ODMD, Kasım 2026); Togg Almanya 2026 ilk yarı tescil verileri; Turkcell 2026 ilk çeyrek raporu"],
  "kapak": {"satirlar": ["TOGG", "İFLAS MI EDİYOR?", "ORTAKLAR ÇIKTI!"], "foto": "ozel/togg_kapak.jpg", "karisim": 0.0, "yazi_merkez": 505, "karartma": 30},
  "seri": "PARA HİKÂYESİ #21", "sahneler": S})
json.dump(d, open("metinler.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
t = json.load(open("telaffuz.json", encoding="utf-8"))
t.update({"exit": "eksit", "Togg": "Tog", "Turkcell'in": "Türksel'in", "Turkcell": "Türksel", "184'er": "yüz seksen dörder", "23'lük": "yirmi üçlük"})
json.dump(t, open("telaffuz.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok", len(S), "sahne", sum(len(s["konusma"].split()) for s in S), "kelime")
